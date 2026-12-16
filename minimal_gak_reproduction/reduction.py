"""Warm-started alphabet reduction, conflict-directed backjumping, and frontier resume."""

from __future__ import annotations

import json
from pathlib import Path
import random
from time import monotonic

from policy import NAMES, SIZE, audit_frontier, audit_witness
from router import TrajectoryRouter


def scheduled_events(
    corpus: dict[str, list[int]],
    event_order: str = "interleaved",
    classes: list[list[tuple[str, int]]] = (),
) -> list[tuple[str, int]]:
    """Build a complete decoding schedule respecting forward order within each message."""
    if event_order == "interleaved":
        longest = max(len(row) for row in corpus.values())
        return [(n, t) for t in range(longest) for n in NAMES if t < len(corpus[n])]
    if event_order == "equality-frontier":
        positions = {n: 0 for n in NAMES}
        events: list[tuple[str, int]] = []
        groups = sorted(classes, key=lambda g: (max(t for _, t in g), sum(t for _, t in g), tuple(g)))
        for group in groups:
            for n, target in sorted(group, key=lambda c: (c[1], NAMES.index(c[0]))):
                while positions[n] <= target:
                    events.append((n, positions[n]))
                    positions[n] += 1
        for n in NAMES:
            events.extend((n, t) for t in range(positions[n], len(corpus[n])))
        return events
    names = event_order.split(",") if "," in event_order else list(NAMES)
    if sorted(names) != sorted(NAMES):
        raise ValueError(f"event_order must list each of {NAMES} once")
    return [(n, t) for n in names for t in range(len(corpus[n]))]


def load_warm_ops(path: Path) -> dict[int, list[int]]:
    """Load operation rows from an existing witness, keyed by selector op[0]."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc = doc.get("witness", doc)
    return {op[0]: list(op) for op in doc["operations"]}


def truncate_to_order(document: dict, events: list[tuple[str, int]]) -> dict:
    """Keep only the assigned contiguous prefix under a new event schedule."""
    lengths = {n: 0 for n in document["plaintexts"]}
    for n, t in events:
        if t >= len(document["plaintexts"][n]):
            break
        lengths[n] = t + 1
    return dict(
        document,
        plaintexts={n: row[:lengths[n]] for n, row in document["plaintexts"].items()},
        full_data=False,
    )


def reduce_search(
    corpus: dict[str, list[int]],
    classes: list[list[tuple[str, int]]],
    alphabet: int,
    *,
    reserve: int = 0,
    seed: int = 1,
    seconds: float = 60.0,
    checkpoint_every: int = 9,
    backtrack: int = 12,
    mode: str = "cool",
    cool_bucket: int = 6,
    event_order: str = "interleaved",
    warm_ops: dict[int, list[int]] | None = None,
    warm_all_symbols: bool = False,
    active_selectors: set[int] | None = None,
    backjump: bool = True,
    backjump_limit: int = 40,
    exclusive_markers: bool = False,
    max_run: int | None = None,
    inequalities: list[tuple[tuple[str, int], tuple[str, int]]] = (),
    lookahead_start: int = 800,
    lookahead_events: int = 0,
    lookahead_candidates: int = 6,
    lookahead_rollouts: int = 1,
    resume_document: dict | None = None,
    rollback_events: int = 0,
    resume_shuffle: int = 0,
    on_progress=None,
) -> tuple[TrajectoryRouter | None, dict]:
    """Run budgeted constructive routing with backjumping and optional frontier resume."""
    if event_order == "shuffled-messages":
        names = list(NAMES)
        random.Random(seed).shuffle(names)
        events = scheduled_events(corpus, ",".join(names), classes)
    else:
        events = scheduled_events(corpus, event_order, classes)

    order = {event: k for k, event in enumerate(events)}
    references = {k: min(group, key=lambda cell: order[cell]) for k, group in enumerate(classes)}

    router = TrajectoryRouter(
        corpus, classes, seed=seed, alphabet=alphabet, reserve=reserve,
        references=references, mode=mode, cool_bucket=cool_bucket,
        exclusive_markers=exclusive_markers, max_run=max_run,
        inequalities=inequalities, lookahead_start=lookahead_start,
        lookahead_events=lookahead_events, lookahead_candidates=lookahead_candidates,
        lookahead_rollouts=lookahead_rollouts,
    )
    router.events = events
    router.event_index = order
    router.alignment_events = [k for k, ev in enumerate(events) if router.is_alignment(*ev)]

    for p, op in (warm_ops or {}).items():
        if p != 0:
            router.set_operation(p, op)
    if warm_all_symbols and warm_ops:
        router.used = {p for p in warm_ops if p != 0}
        if len(router.used) > alphabet:
            raise ValueError("warm operation table exceeds alphabet budget")
    if active_selectors is not None:
        router.used = set(active_selectors)
        if len(router.used) > alphabet or not router.used <= set(range(1, SIZE)):
            raise ValueError("invalid active selector set")

    # Optional frontier resume: replay saved prefix, roll back N events, shuffle unread entries.
    initial_k = 0
    if resume_document is not None:
        if warm_ops is None:
            raise ValueError("resuming a frontier requires warm_ops from the frontier")
        selectors = [op[0] for op in resume_document["operations"]]
        available = resume_document["plaintexts"]
        available_k = 0
        for name, t in events:
            if t >= len(available[name]):
                break
            available_k += 1
        if available_k != sum(map(len, available.values())):
            raise ValueError("frontier is not a contiguous prefix of event_order")

        initial_k = max(0, available_k - rollback_events)
        router.used = set(selectors) if active_selectors is None else set(active_selectors)
        if len(router.used) > alphabet:
            raise ValueError("resume source exceeds alphabet budget")

        for ev, (name, t) in enumerate(events[:initial_k]):
            sym = selectors[available[name][t]]
            if sym not in router.used or router.natural_symbol(name, t) != sym:
                raise ValueError(f"resume prefix fails replay at {name}:{t}")
            if router.symbol_blocked(name, sym):
                raise ValueError(f"resume prefix violates constraints at {name}:{t}")
            cls = router.cell_class.get((name, t))
            if cls is not None:
                if cls in router.class_symbol and router.class_symbol[cls] != sym:
                    raise ValueError(f"resume prefix violates equality class at {name}:{t}")
                router.class_symbol[cls] = sym
            t0, landings = router.card_path(name, t, corpus[name][t])
            for s, landing in zip(range(t0 + 1, t), landings):
                p = router.decoded[name][s]
                router.read[p].add(landing)
                router.read_event.setdefault((p, landing), ev)
            router.decoded[name].append(sym)
            router.uses[sym] = router.uses.get(sym, 0) + 1

        for _ in range(resume_shuffle):
            eligible = [
                (p, list(set(range(1, SIZE)) - router.read[p]))
                for p in sorted(router.used)
            ]
            eligible = [(p, pos) for p, pos in eligible if len(pos) >= 2]
            if not eligible:
                break
            p, pos = router.rng.choice(eligible)
            i, j = router.rng.sample(pos, 2)
            router.swap(p, i, j)

        if resume_shuffle and router.decode_all({n: len(r) for n, r in router.decoded.items()}) != router.decoded:
            raise AssertionError("unread resume_shuffle altered assigned prefix")

    checkpoints = {initial_k: router.snapshot()}
    k = initial_k
    furthest = initial_k
    failures = 0
    backjumps = 0
    fail_count: dict[int, int] = {}
    started = monotonic()
    router.deadline = started + seconds

    while k < len(events):
        if monotonic() - started >= seconds:
            return None, {
                "status": "timeout",
                "furthest_event": furthest,
                "furthest_cell": list(events[furthest]),
                "failures": failures,
                "backjumps": backjumps,
                "seconds": monotonic() - started,
            }
        name, t = events[k]
        router.k = k
        if router.step(name, t):
            k += 1
            if k > furthest:
                furthest = k
                if on_progress is not None:
                    on_progress(router, k)
            if k % checkpoint_every == 0:
                checkpoints[k] = router.snapshot()
            continue

        failures += 1
        fail_count[k] = fail_count.get(k, 0) + 1
        target: int | None = None

        if backjump and fail_count[k] <= backjump_limit:
            for event, entry in router.blockers(name, t):
                if entry not in router.taboo.get(event, set()):
                    for later in [e for e in router.taboo if e > event]:
                        del router.taboo[later]
                    router.taboo.setdefault(event, set()).add(entry)
                    target = max([c for c in checkpoints if c <= event] or [min(checkpoints)])
                    backjumps += 1
                    break

        if target is None:
            depth = 1 + min(backtrack, failures // 25) + router.rng.randrange(2)
            keys = sorted(c for c in checkpoints if c < k) or [min(checkpoints)]
            target = keys[max(0, len(keys) - depth)]

        for later in [c for c in checkpoints if c > target]:
            del checkpoints[later]
        router.restore(checkpoints[target])
        router.rng.seed(router.rng.random() + failures)
        k = target

    return router, {
        "status": "complete",
        "furthest_event": len(events),
        "failures": failures,
        "backjumps": backjumps,
        "seconds": monotonic() - started,
    }


def save_frontier(
    router: TrajectoryRouter,
    corpus: dict[str, list[int]],
    classes: list[list[tuple[str, int]]],
    output_dir: Path,
    event_order: str,
    exclusive_markers: bool = False,
    max_run: int | None = None,
) -> dict:
    """Export and independently audit an assigned-prefix frontier."""
    doc = router.export_frontier()
    doc["event_order"] = event_order
    audit = audit_frontier(corpus, doc, classes, exclusive_markers=exclusive_markers, max_run=max_run)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "frontier.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    (output_dir / "frontier_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    return audit


def save_witness(
    router: TrajectoryRouter,
    corpus: dict[str, list[int]],
    classes: list[list[tuple[str, int]]],
    report: list[dict],
    output_dir: Path,
    exclusive_markers: bool = False,
    max_run: int | None = None,
) -> dict:
    """Export and independently audit a complete 1,036-card witness."""
    doc = router.export_witness(classes, report)
    audit = audit_witness(corpus, doc, classes, exclusive_markers=exclusive_markers, max_run=max_run)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "witness.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    (output_dir / "independent_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    return audit
