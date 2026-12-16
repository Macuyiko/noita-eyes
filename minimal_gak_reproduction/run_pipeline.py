"""Self-contained CLI for constructive GAK witness search and alphabet reduction."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

from policy import POLICY_TARGETS, audit_witness, build_policy, load_corpus, top_card_screen
from reduction import load_warm_ops, reduce_search, save_frontier, save_witness, scheduled_events, truncate_to_order

DEFAULT_ORDER = "W1,E3,E5,E4,W4,E2,E1,W3,W2"


def cmd_construct(args) -> int:
    corpus = load_corpus()
    classes, report = build_policy(corpus, args.target)
    if classes and top_card_screen(corpus, classes):
        raise SystemExit("Policy failed top-card screen")
    warm_ops = load_warm_ops(args.warm_start) if args.warm_start else None
    active = None
    if args.drop_selector is not None:
        if warm_ops is None:
            raise SystemExit("--drop-selector requires --warm-start")
        active = set(warm_ops) - {args.drop_selector}

    best_k = 0
    def on_progress(router, k):
        nonlocal best_k
        if k > best_k:
            best_k = k
            if args.save_frontier:
                save_frontier(router, corpus, classes, args.output_dir, args.order,
                              exclusive_markers=args.exclusive_markers, max_run=args.max_run)

    router, status = reduce_search(
        corpus, classes, args.alphabet,
        reserve=args.reserve, seed=args.seed, seconds=args.seconds,
        mode=args.mode, event_order=args.order, warm_ops=warm_ops,
        warm_all_symbols=args.activate_bank, active_selectors=active,
        backjump=not args.no_backjump, exclusive_markers=args.exclusive_markers,
        max_run=args.max_run, lookahead_start=args.lookahead_start,
        lookahead_events=args.lookahead_events, on_progress=on_progress,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if router is not None:
        audit = save_witness(router, corpus, classes, report, args.output_dir,
                             exclusive_markers=args.exclusive_markers, max_run=args.max_run)
        status["audit"] = audit
    (args.output_dir / "result.json").write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(status, indent=2))
    return 0 if router is not None else 1


def cmd_resume(args) -> int:
    corpus = load_corpus()
    classes, report = build_policy(corpus, args.target)
    frontier = json.loads(args.frontier.read_text(encoding="utf-8"))
    order = args.order or frontier.get("event_order", DEFAULT_ORDER)
    if args.truncate_to_order:
        frontier = truncate_to_order(frontier, scheduled_events(corpus, order, classes))
    warm_ops = {op[0]: list(op) for op in frontier["operations"]}
    active = set(warm_ops) - {args.drop_selector} if args.drop_selector is not None else None

    best_k = 0
    def on_progress(router, k):
        nonlocal best_k
        if k > best_k:
            best_k = k
            if args.save_frontier:
                save_frontier(router, corpus, classes, args.output_dir, order,
                              exclusive_markers=args.exclusive_markers, max_run=args.max_run)

    router, status = reduce_search(
        corpus, classes, args.alphabet,
        seed=args.seed, seconds=args.seconds, mode=args.mode,
        event_order=order, warm_ops=warm_ops, active_selectors=active,
        backjump=not args.no_backjump, exclusive_markers=args.exclusive_markers,
        max_run=args.max_run, lookahead_start=args.lookahead_start,
        lookahead_events=args.lookahead_events,
        resume_document=frontier, rollback_events=args.rollback_events,
        resume_shuffle=args.resume_shuffle, on_progress=on_progress,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if router is not None:
        audit = save_witness(router, corpus, classes, report, args.output_dir,
                             exclusive_markers=args.exclusive_markers, max_run=args.max_run)
        status["audit"] = audit
    (args.output_dir / "result.json").write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(status, indent=2))
    return 0 if router is not None else 1


def _truncate_prefix(corpus: dict[str, list[int]], doc: dict,
                     events: list[tuple[str, int]], k: int) -> dict:
    lengths = {n: 0 for n in corpus}
    for n, t in events[:k]:
        lengths[n] = t + 1
    return dict(
        doc,
        plaintexts={n: row[:lengths[n]] for n, row in doc["plaintexts"].items()},
        full_data=False,
    )


def cmd_fullrun(args) -> int:
    """Run the full multi-stage reduction pipeline toward a target alphabet (e.g. 36-37)."""
    from time import monotonic

    corpus = load_corpus()
    classes, report = build_policy(corpus, args.target)
    if classes and top_card_screen(corpus, classes):
        raise SystemExit("Policy failed top-card screen")

    # Block-first orders that consistently decode the linked W1/E3/E5/E4 core.
    orders = [
        "W1,E3,E5,E4,W4,E2,E1,W3,W2",
        "W1,E3,E5,E4,W4,E2,W3,E1,W2",
    ]
    markers = {row[0] for row in corpus.values()}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    started = monotonic()
    deadline = started + args.seconds
    max_run = None if args.max_run == 0 else args.max_run
    seed_seq = args.seed

    def next_seed() -> int:
        nonlocal seed_seq
        seed_seq += 1
        return seed_seq

    def save_best(document: dict, tag: str) -> None:
        audit_witness(corpus, document, classes, exclusive_markers=args.exclusive_markers, max_run=max_run)
        path = args.output_dir / f"witness_a{document['alphabet_size']}.json"
        path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        (args.output_dir / "best_witness.json").write_text(
            json.dumps(document, indent=2) + "\n", encoding="utf-8"
        )
        elapsed = monotonic() - started
        print(f"    saved {path.name} ({tag}, t={elapsed:.1f}s)", flush=True)

    # ------------------------------------------------------------------
    # Stage 1: Multi-seed initial construction (or load --warm-start)
    # ------------------------------------------------------------------
    best_doc = None
    best_order = orders[0]
    if args.warm_start is not None:
        best_doc = json.loads(args.warm_start.read_text(encoding="utf-8"))
        audit_witness(corpus, best_doc, classes, exclusive_markers=args.exclusive_markers, max_run=max_run)
        print(f"[Stage 1/3] Loaded warm-start witness: {best_doc['alphabet_size']} symbols from {args.warm_start}", flush=True)
        save_best(best_doc, "stage1-warm-loaded")
    else:
        print(f"[Stage 1/3] Initial construction (target={args.target}, goal<={args.target_alphabet}, max_run={max_run})", flush=True)
        for i in range(args.init_seeds):
            rem = deadline - monotonic()
            if rem <= 1.0:
                break
            ord_i = orders[i % len(orders)]
            s = next_seed()
            r, st = reduce_search(
                corpus, classes, alphabet=82, reserve=18, seed=s,
                seconds=min(4.0, rem), mode="cool", event_order=ord_i,
                backjump=True, exclusive_markers=args.exclusive_markers, max_run=max_run,
            )
            if r is not None:
                doc = r.export_witness(classes, report)
                print(f"  seed {s} ({ord_i[-8:]}): {doc['alphabet_size']} symbols in {st['seconds']:.2f}s (bj={st['backjumps']})", flush=True)
                if best_doc is None or doc["alphabet_size"] < best_doc["alphabet_size"]:
                    best_doc = doc
                    best_order = ord_i
            else:
                print(f"  seed {s} ({ord_i[-8:]}): stalled at {st['furthest_event']}/1036", flush=True)
        if best_doc is None:
            print("Stage 1 failed to produce an initial witness within the budget.", flush=True)
            return 1
        save_best(best_doc, "stage1-initial")

    # ------------------------------------------------------------------
    # Stage 2: Warm-started cool reduction (budget best - 1)
    # ------------------------------------------------------------------
    print(f"\n[Stage 2/3] Warm-started cool reduction from {best_doc['alphabet_size']} symbols", flush=True)
    while best_doc["alphabet_size"] > args.target_alphabet and monotonic() < deadline:
        target_a = best_doc["alphabet_size"] - 1
        warm = {op[0]: list(op) for op in best_doc["operations"]}
        advanced = False
        for off in range(4):
            rem = deadline - monotonic()
            if rem <= 1.0:
                break
            ord_i = orders[(orders.index(best_order) + off) % len(orders)]
            r, st = reduce_search(
                corpus, classes, alphabet=target_a,
                reserve=min(14, max(0, target_a - 28)),
                seed=next_seed(), seconds=min(5.0, rem), mode="cool", event_order=ord_i,
                warm_ops=warm, backjump=True,
                exclusive_markers=args.exclusive_markers, max_run=max_run,
            )
            if r is not None:
                best_doc = r.export_witness(classes, report)
                best_order = ord_i
                print(f"  warm cool -> {best_doc['alphabet_size']} symbols in {st['seconds']:.2f}s", flush=True)
                save_best(best_doc, "stage2-warm-cool")
                advanced = True
                break
        if not advanced:
            print(f"  warm cool plateaued at {best_doc['alphabet_size']} -> switching to adaptive drop-selector + diversification", flush=True)
            break

    # ------------------------------------------------------------------
    # Stage 3: Adaptive drop-selector + frontier-chaining + diversification
    # Runs until goal alphabet is reached or --seconds expires.
    # ------------------------------------------------------------------
    def push_drop(base_doc: dict, base_order: str, sel: int, target_a: int, budget_sec: float):
        events = scheduled_events(corpus, base_order, classes)
        warm = {op[0]: list(op) for op in base_doc["operations"]}
        idx = next(i for i, op in enumerate(base_doc["operations"]) if op[0] == sel)
        first_k = next((k for k, (n, t) in enumerate(events) if base_doc["plaintexts"][n][t] == idx), len(events))
        active = set(warm) - {sel}
        best_k = first_k
        best_front = _truncate_prefix(corpus, base_doc, events, first_k)
        sub_end = min(deadline, monotonic() + budget_sec)
        stagnant = 0
        r_i = 0

        while monotonic() < sub_end and stagnant < 6:
            r_i += 1
            if r_i % 4 == 1:
                rb, shuf, mode, la_ev, sec = 6, 12, "random", 0, 2.5
            elif r_i % 4 == 2:
                rb, shuf, mode, la_ev, sec = 16, 24, "cool", 16 if best_k >= 970 else 0, 3.5
            elif r_i % 4 == 3:
                rb, shuf, mode, la_ev, sec = 32, 48, "random", 24 if best_k >= 990 else 0, 4.5
            else:
                rb, shuf, mode, la_ev, sec = 64, 64, "cool", 0, 4.0

            rem = sub_end - monotonic()
            if rem <= 0.4:
                break
            state = [best_k, best_front]

            def on_prog(rtr, k):
                if k > state[0]:
                    state[0] = k
                    state[1] = rtr.export_frontier()

            r, st = reduce_search(
                corpus, classes, alphabet=target_a, reserve=0, seed=next_seed(),
                seconds=min(sec, rem), mode=mode, event_order=base_order,
                warm_ops={op[0]: list(op) for op in best_front["operations"]},
                active_selectors=active, backjump=True,
                exclusive_markers=args.exclusive_markers, max_run=max_run,
                lookahead_start=max(700, best_k - rb), lookahead_events=la_ev,
                lookahead_candidates=6, lookahead_rollouts=1,
                resume_document=best_front, rollback_events=rb, resume_shuffle=shuf,
                on_progress=on_prog,
            )
            if r is not None:
                return r.export_witness(classes, report), 1036, None, st
            if state[0] > best_k:
                print(f"    drop {sel}: {best_k} -> {state[0]}/1036 ({mode} rb={rb} shuf={shuf} la={la_ev})", flush=True)
                best_k, best_front = state
                stagnant = 0
                if best_k >= 1010:
                    sub_end = min(deadline, max(sub_end, monotonic() + 18.0))
            else:
                stagnant += 1
        return None, best_k, best_front, None

    def diversify(base_doc: dict, base_order: str) -> tuple[dict, str]:
        cur = base_doc["alphabet_size"]
        alt_order = orders[1] if base_order == orders[0] else orders[0]
        # Try increasingly deep rollbacks on the current full witness to obtain a fresh key.
        for rb, shuf, ord_s in [
            (120, 80, alt_order),
            (160, 120, base_order),
            (220, 160, alt_order),
            (320, 200, base_order),
        ]:
            rem = deadline - monotonic()
            if rem <= 1.0:
                break
            events = scheduled_events(corpus, ord_s, classes)
            front = truncate_to_order(base_doc, events)
            r, _ = reduce_search(
                corpus, classes, alphabet=cur, reserve=0, seed=next_seed(),
                seconds=min(6.0, rem), mode="random", event_order=ord_s,
                warm_ops={op[0]: list(op) for op in base_doc["operations"]},
                backjump=True, exclusive_markers=args.exclusive_markers, max_run=max_run,
                resume_document=front, rollback_events=rb, resume_shuffle=shuf,
            )
            if r is not None:
                nd = r.export_witness(classes, report)
                if nd["plaintexts"] != base_doc["plaintexts"]:
                    print(f"  [diversify] fresh {cur}-symbol key (rb={rb}, ord={ord_s[-8:]})", flush=True)
                    return nd, ord_s
        # Fallback: warm-start a fresh cur-symbol reconstruction with reserve.
        rem = deadline - monotonic()
        if rem > 1.0:
            r, _ = reduce_search(
                corpus, classes, alphabet=cur, reserve=min(10, max(0, cur - 28)),
                seed=next_seed(), seconds=min(6.0, rem), mode="cool", event_order=alt_order,
                warm_ops={op[0]: list(op) for op in base_doc["operations"]},
                backjump=True, exclusive_markers=args.exclusive_markers, max_run=max_run,
            )
            if r is not None:
                nd = r.export_witness(classes, report)
                if nd["plaintexts"] != base_doc["plaintexts"]:
                    print(f"  [diversify] rebuilt {cur}-symbol key via warm-cool ({alt_order[-8:]})", flush=True)
                    return nd, alt_order
        return base_doc, alt_order

    if best_doc["alphabet_size"] > args.target_alphabet and monotonic() < deadline:
        print(f"\n[Stage 3/3] Adaptive drop-selector + frontier-chaining + diversification ({best_doc['alphabet_size']} -> {args.target_alphabet})", flush=True)

    cycle = 0
    best_global_k = 0
    while best_doc["alphabet_size"] > args.target_alphabet and monotonic() < deadline:
        cycle += 1
        cur = best_doc["alphabet_size"]
        events = scheduled_events(corpus, best_order, classes)
        cands = []
        for idx, op in enumerate(best_doc["operations"]):
            sel = op[0]
            if sel in markers:
                continue
            first_k = next((k for k, (n, t) in enumerate(events) if best_doc["plaintexts"][n][t] == idx), len(events))
            cands.append((first_k, sel))
        cands.sort(reverse=True)

        print(f"  [cycle {cycle} @ {cur} symbols, ord={best_order[-8:]}, rem={deadline - monotonic():.0f}s]", flush=True)
        advanced = False
        cycle_best_k = 0
        for first_k, sel in cands[:args.drop_candidates]:
            if monotonic() >= deadline:
                break
            doc_new, bk, bf, st = push_drop(best_doc, best_order, sel, cur - 1, args.candidate_seconds)
            cycle_best_k = max(cycle_best_k, bk)
            if bk > best_global_k and bf is not None:
                best_global_k = bk
                (args.output_dir / "best_frontier.json").write_text(
                    json.dumps(dict(bf, event_order=best_order), indent=2) + "\n",
                    encoding="utf-8",
                )
            if doc_new is not None:
                best_doc = doc_new
                best_global_k = 0
                print(f"  ==> REDUCED to {best_doc['alphabet_size']} symbols (dropped {sel}, bj={st['backjumps']})", flush=True)
                save_best(best_doc, f"stage3-drop-{sel}")
                advanced = True
                break

        if not advanced and monotonic() < deadline:
            print(f"  cycle {cycle} plateaued at {cur} symbols (best partial {cycle_best_k}/1036) -> diversifying key", flush=True)
            best_doc, best_order = diversify(best_doc, best_order)

    print(f"\nDone ({monotonic() - started:.1f}s): best verified witness has {best_doc['alphabet_size']} symbols -> {args.output_dir / 'best_witness.json'}", flush=True)
    return 0 if best_doc["alphabet_size"] <= args.target_alphabet else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("construct", help="Construct / warm-reduce a full witness")
    c.add_argument("--target", choices=POLICY_TARGETS, default="site18_e4c0_prefix_markers")
    c.add_argument("--alphabet", type=int, default=45)
    c.add_argument("--reserve", type=int, default=0)
    c.add_argument("--mode", choices=("cool", "hot", "random"), default="cool")
    c.add_argument("--order", default=DEFAULT_ORDER)
    c.add_argument("--warm-start", type=Path)
    c.add_argument("--activate-bank", action="store_true")
    c.add_argument("--drop-selector", type=int)
    c.add_argument("--exclusive-markers", action="store_true")
    c.add_argument("--max-run", type=int, default=3)
    c.add_argument("--lookahead-start", type=int, default=800)
    c.add_argument("--lookahead-events", type=int, default=24)
    c.add_argument("--no-backjump", action="store_true")
    c.add_argument("--save-frontier", action="store_true")
    c.add_argument("--seed", type=int, default=1)
    c.add_argument("--seconds", type=float, default=60.0)
    c.add_argument("--output-dir", type=Path, required=True)
    c.set_defaults(func=cmd_construct)

    r = sub.add_parser("resume", help="Resume a saved partial frontier with rollback/shuffle")
    r.add_argument("--frontier", type=Path, required=True)
    r.add_argument("--target", choices=POLICY_TARGETS, default="site18_e4c0_prefix_markers")
    r.add_argument("--alphabet", type=int, required=True)
    r.add_argument("--mode", choices=("cool", "hot", "random"), default="cool")
    r.add_argument("--order", help="override saved event order")
    r.add_argument("--truncate-to-order", action="store_true")
    r.add_argument("--drop-selector", type=int)
    r.add_argument("--rollback-events", type=int, default=10)
    r.add_argument("--resume-shuffle", type=int, default=16)
    r.add_argument("--exclusive-markers", action="store_true")
    r.add_argument("--max-run", type=int, default=3)
    r.add_argument("--lookahead-start", type=int, default=800)
    r.add_argument("--lookahead-events", type=int, default=24)
    r.add_argument("--no-backjump", action="store_true")
    r.add_argument("--save-frontier", action="store_true")
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--seconds", type=float, default=60.0)
    r.add_argument("--output-dir", type=Path, required=True)
    r.set_defaults(func=cmd_resume)

    f = sub.add_parser("fullrun", help="Run multi-stage search toward 36-37 symbols with live progress")
    f.add_argument("--target", choices=POLICY_TARGETS, default="site18_e4c0_prefix_markers")
    f.add_argument("--target-alphabet", type=int, default=37)
    f.add_argument("--seconds", type=float, default=300.0)
    f.add_argument("--warm-start", type=Path, help="start directly from an existing verified witness (e.g. fullrun_out/best_witness.json)")
    f.add_argument("--init-seeds", type=int, default=6)
    f.add_argument("--drop-candidates", type=int, default=6)
    f.add_argument("--candidate-seconds", type=float, default=12.0, help="base budget per dropped selector before diversifying")
    f.add_argument("--exclusive-markers", action="store_true", default=True)
    f.add_argument("--no-exclusive-markers", dest="exclusive_markers", action="store_false")
    f.add_argument("--max-run", type=int, default=3, help="body run-length cap (0 disables)")
    f.add_argument("--seed", type=int, default=1)
    f.add_argument("--output-dir", type=Path, default=Path("fullrun_out"))
    f.set_defaults(func=cmd_fullrun)

    return p


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
