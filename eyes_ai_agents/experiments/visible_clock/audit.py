"""Independently check phase counts with a transition-equality graph."""

from collections import defaultdict
from itertools import combinations, product
import json
from pathlib import Path

from run import CORPUS, HERE, RELATIONS, check, sha


def conflicts(edges, pairs):
    graph = defaultdict(set)
    for left, right in pairs:
        graph[left].add(right)
        graph[right].add(left)
    while graph:
        visit = [next(iter(graph))]
        component = []
        while visit:
            key = visit.pop()
            if key in graph:
                component.append(key)
                visit.extend(graph.pop(key))
        for x, y in combinations(component, 2):
            if (x[0] == y[0]) != (x[1] == y[1]):
                yield x, y


def physical_control():
    events, phases, groups = [], [], defaultdict(list)
    alphabet = range(5)
    for actual_phase, older, recent in product(range(2), alphabet, alphabet):
        if older == recent:
            continue
        ring = [x for x in alphabet if x != recent]
        for symbol in range(4):
            new = ring[(ring.index(older)+symbol+actual_phase) % 4]
            i = len(events)
            events.append((i, 2, (older, recent), (recent, new)))
            phases.append(actual_phase)
            groups[symbol].append(i)
    assert len(events) == 160
    for equal_input in groups.values():
        assert len({(phases[i], events[i][2]) for i in equal_input}) == 40
        assert len({(1-phases[i], events[i][3]) for i in equal_input}) == 40
    pairs = [(group[0], i) for group in groups.values() for i in group[1:]]
    assert check(events, pairs, phases, 2) is None
    assert check(events, pairs, [0]*len(events), 2) is not None


def phase_norm(x, y, positions):
    p, t = positions[x]
    q, u = positions[y]
    return (p, q, u-t) if p < q or (p == q and u >= t) else (q, p, t-u)


def geometrical(rows, spans, case):
    d = case["depth"]
    events, locations, positions = [], {}, []
    for panel, (name, row) in enumerate(rows.items()):
        for t in range(case["start"]+d, len(row)):
            locations[name, t] = len(events)
            positions.append((panel, t))
            events.append((tuple(row[t-d:t]), tuple(row[t-d+1:t+1])))
    pairs = [(locations[p, a+i], locations[q, b+i]) for p,a,q,b,n in spans
             for i in range(case["trim"], n) if min(a+i, b+i) >= case["start"]+d]
    return events, pairs, positions


def main():
    data = HERE/"result.json"
    report = json.loads(data.read_bytes())
    rows = json.loads(CORPUS.read_bytes())["full"]
    assert len(report["cases"]) == 224 and sum(map(len, rows.values())) == 1036
    assert report["corpus_sha256"] == sha(CORPUS) and report["spans_sha256"] == sha(RELATIONS)
    assert report["source_sha256"] == sha(HERE/"run.py")
    physical_control()
    assignments = 0
    conditions = []
    for case in report["cases"]:
        period = case["period"]
        events, pairs, positions = geometrical(rows, report["spans"], case)
        assert case["pair_count"] == len(pairs)
        direct = {(x,y) for x, y in pairs
                  if (events[x][0] == events[y][0]) != (events[x][1] == events[y][1])}
        active = sorted({positions[i][0] for pair in pairs for i in pair})
        assert active == case["active"]
        observed = [0,0,0]
        for offset in product(range(period), repeat=len(active)-1):
            phase = dict(zip(active, (0, *offset)))

            def state(i):
                p,t = positions[i]
                a,b = events[i]
                now = (phase[p]+t) % period
                return (now,a), ((now+1) % period,b)

            phase_pairs = [(state(x), state(y)) for x,y in pairs]
            directly = any(state(x)[0][0] == state(y)[0][0] for x,y in direct)
            contradictory = next(conflicts(events, phase_pairs), None) is not None
            assert not directly or contradictory
            observed[0 if directly else 1 if contradictory else 2] += 1
            if not any(offset):
                assert contradictory == bool(case["shared"])
        assert observed == case["counts"]
        assignments += sum(observed)
        if period == 1:
            inequalities = sorted({phase_norm(x,y,positions) for x,y in direct})
            by_edge = defaultdict(list)
            for i, edge in enumerate(events):
                by_edge[edge].append(i)
            # Ignoring phase for equality closure can only add conflicts.
            safe = {(p,q,d) for p,q,d in inequalities}
            potential = {phase_norm(i,j,positions)
                         for x,y in conflicts(events, [(events[x],events[y]) for x,y in pairs])
                         for i in by_edge[x] for j in by_edge[y]}
            conditions.append(dict(start=case["start"], trim=case["trim"], depth=case["depth"],
                                   direct=inequalities, auxiliary=sorted(potential-safe)))
    receipt = dict(status="PASS", assignments=assignments, result_sha256=sha(data),
                   audit_sha256=sha(Path(__file__)), panel_names=list(rows), conditions=conditions)
    (HERE/"audit.json").write_text(json.dumps(receipt, separators=(",", ":")), encoding="utf-8")
    print("Verified", assignments, "phase settings")
    for row in conditions:
        if row["start"] == 0 and row["depth"] in (1,2,3,13,14):
            print(row["trim"], row["depth"], row["direct"], len(row["auxiliary"]))


if __name__ == "__main__":
    main()
