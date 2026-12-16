"""Build a closed, forward-decodable one-eye, two-phase witness."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

from run import CORPUS, HERE, sha


def assign_classes(rows, spans, phases, start, trim):
    edge = {(p,t): ((t+phases[j]) % 2, r[t-1], r[t])
            for j, (p,r) in enumerate(rows.items()) for t in range(start+1, len(r))}
    groups = {v: {v} for v in edge.values()}
    for p,a,q,b,n in spans:
        for i in range(trim, n):
            x,y = edge[p,a+i], edge[q,b+i]
            if groups[x] is not groups[y]:
                union = groups[x] | groups[y]
                for member in union:
                    groups[member] = union
    root = {v: min(group) for v, group in groups.items()}
    incidence = defaultdict(list)
    for phase, a, b in root:
        leader = root[phase,a,b]
        incidence[0,phase,a].append(leader)
        incidence[1,phase,b].append(leader)
    neighbors = {c: set() for c in set(root.values())}
    for leaders in incidence.values():
        assert len(leaders) == len(set(leaders))
        for x, y in combinations(leaders, 2):
            neighbors[x].add(y)
            neighbors[y].add(x)
    return root, neighbors, max(map(len, incidence.values()))


def colour(neighbors, width):
    available = set(neighbors)
    used = Counter()
    assigned, blocked = {}, defaultdict(set)
    while available:
        x = max(available, key=lambda i: (len(blocked[i]), len(neighbors[i]), i))
        choices = set(range(width)) - blocked[x]
        if not choices:
            raise ValueError("Colouring failed")
        v = min(choices, key=lambda j: (used[j], j))
        available.remove(x)
        assigned[x] = v
        used[v] += 1
        for other in neighbors[x] & available:
            blocked[other].add(v)
    return assigned


def extend(required, taken, size):
    residual = set(range(size)) - set(required.values())
    options = {a: sorted(residual-taken[a]) for a in range(size) if a not in required}
    owners = {}

    def move(a, visited):
        for b in options[a]:
            if b in visited:
                continue
            visited.add(b)
            if b not in owners or move(owners[b], visited):
                owners[b] = a
                return True
        return False

    for a in sorted(options, key=lambda x: (len(options[x]), x)):
        if not move(a, set()):
            raise ValueError("Completion failed")
    output = required | {a:b for b,a in owners.items()}
    return [output[a] for a in range(size)]


def complete(rows, spans, phases, start, trim, width):
    leaders, neighbors, lower = assign_classes(rows, spans, phases, start, trim)
    code = colour(neighbors, width)
    required = defaultdict(dict)
    for edge, leader in leaders.items():
        phase,a,b = edge
        required[phase, code[leader]][a] = b
    table = []
    for phase in range(2):
        taken = {a:{a} for a in range(83)}
        for u in range(width):
            for a,b in required[phase,u].items():
                taken[a].add(b)
        matchings = []
        for u in range(width):
            matching = extend(required[phase,u], taken, 83)
            matchings.append(matching)
            for a,b in enumerate(matching):
                taken[a].add(b)
        table.append(matchings)
    return dict(lower=lower, table=table, observed=len(leaders), classes=len(neighbors))


def main():
    raw = (HERE/"result.json").read_bytes()
    report = json.loads(raw)
    rows = json.loads(CORPUS.read_bytes())["full"]
    assert report["corpus_sha256"] == sha(CORPUS)
    # One frozen fitting attempt at width 37 for each recorded entry policy.
    # Select the first lexicographic surviving phase assignment beforehand.
    fits = []
    for case in report["cases"]:
        if case["period"] == 2 and case["depth"] == 1:
            phases = case["examples"][2][0]
            fit = complete(rows, report["spans"], phases, case["start"], case["trim"], 37)
            fits.append(dict(start=case["start"], trim=case["trim"], phases=phases, **fit))
            print(case["start"], case["trim"], phases, fit["lower"], fit["observed"], flush=True)
    receipt = dict(fits=fits, phase_result_sha256=sha(HERE/"result.json"),
                   corpus_sha256=sha(CORPUS), source_sha256=sha(Path(__file__)))
    (HERE/"completion.json").write_text(json.dumps(receipt,separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
