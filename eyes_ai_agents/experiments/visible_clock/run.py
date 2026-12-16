"""Check observed transition injectivity for periodic visible suffix states."""

import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
RELATIONS = HERE.parent/"large_eye_orbits/result.json"
PERIODS = range(1, 5)
DEPTHS = range(1, 15)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def setup(rows, spans, start, depth, trim):
    panels = list(rows)
    ids, events = {}, []
    for panel, (name, row) in enumerate(rows.items()):
        for t in range(start+depth, len(row)):
            ids[name, t] = len(events)
            events.append((panel, t, tuple(row[t-depth:t]), tuple(row[t-depth+1:t+1])))
    pairs = [(ids[p, a+i], ids[q, b+i]) for p, a, q, b, n in spans
             for i in range(trim, n) if (p, a+i) in ids and (q, b+i) in ids]
    return panels, events, pairs


def literal_conflict(left, right):
    _, _, before, after = left
    _, _, other_before, other_after = right
    return (before == other_before) != (after == other_after)


def check(events, pairs, phases, period):
    state = [((t+phases[p]) % period, a, b) for p, t, a, b in events]
    link = list(range(len(state)))

    def root(i):
        while link[i] != i:
            link[i] = link[link[i]]
            i = link[i]
        return i

    seen = {}
    for i, edge in enumerate(state):
        old = seen.setdefault(edge, i)
        link[i] = old
    for i, j in pairs:
        link[root(i)] = root(j)
    before, after = {}, {}
    for i, (phase, a, b) in enumerate(state):
        colour = root(i)
        old = before.setdefault((colour, phase, a), i)
        if state[old][2] != b:
            return ["forward", old, i]
        old = after.setdefault((colour, phase, b), i)
        if state[old][1] != a:
            return ["reverse", old, i]
    return None


def enumerate_phases(events, pairs, period, active, n):
    direct = [(i, j) for i, j in pairs if literal_conflict(events[i], events[j])]
    count = [0, 0, 0]
    example = [None, None, None]
    for offsets in itertools.product(range(period), repeat=len(active)-1):
        phases = [0]*n
        for p, phase in zip(active[1:], offsets):
            phases[p] = phase
        for i, j in direct:
            p, t, *_ = events[i]
            q, u, *_ = events[j]
            if (phases[p]+t-phases[q]-u) % period == 0:
                kind, conflict = 0, [i, j]
                break
        else:
            conflict = check(events, pairs, phases, period)
            kind = 1 if conflict else 2
        count[kind] += 1
        if example[kind] is None:
            example[kind] = [phases, conflict]
    return dict(counts=count, examples=example)


def main():
    rows = json.loads(CORPUS.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    prior = json.loads(RELATIONS.read_bytes())
    assert prior["corpus_sha256"] == sha(CORPUS)
    all_spans = prior["spans"][:8]
    results = []
    for start, trim, depth in itertools.product((0, 1), (0, 1), DEPTHS):
        panels, events, pairs = setup(rows, all_spans, start, depth, trim)
        active = sorted({events[i][0] for pair in pairs for i in pair})
        for period in PERIODS:
            value = enumerate_phases(events, pairs, period, active, len(panels))
            shared = check(events, pairs, [0]*len(panels), period)
            results.append(dict(start=start, trim=trim, depth=depth, period=period,
                                pair_count=len(pairs), active=active, shared=shared, **value))
        print(start, trim, depth, [r["counts"][-1] for r in results[-4:]],
              [r["shared"] is None for r in results[-4:]], flush=True)
    # Panels absent from every tie can only add occurrences of an already named
    # transition or standalone singleton equalities. Their phases are immaterial.
    report = dict(cases=results, spans=all_spans, corpus_sha256=sha(CORPUS),
                  spans_sha256=sha(RELATIONS), source_sha256=sha(Path(__file__)),
                  coordinates="zero-based, header-inclusive, half-open")
    (HERE/"result.json").write_text(json.dumps(report, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
