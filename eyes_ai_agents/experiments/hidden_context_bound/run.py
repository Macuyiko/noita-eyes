import itertools
import json
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "data/corpus.json"
WINDOWS = (
    ("E2", 39, "E2", 74, 32),
    ("E4", 57, "E5", 58, 33),
    ("E4", 68, "W4", 71, 34),
    ("E1", 33, "W1", 33, 17),
)
COPIES = (("E2", 45), ("E2", 80), ("W1", 40), ("W1", 70))
REPEATS = (0, 1, 2, 4, 5, 7, 8, 10, 12, 17)


def digest(path):
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair(a, b):
    return (a, b) if a < b else (b, a)


def partition(ties):
    classes = []
    for group in ties:
        values = set(group)
        touched = [c for c in classes if c & values]
        classes = [c for c in classes if c not in touched]
        classes.append(values.union(*touched))
    return tuple(sorted(tuple(sorted(c)) for c in classes if len(c) > 1))


def bounds(rows, inputs):
    def prev(state):
        panel, i = state
        assert i > 0
        return panel, i - 1

    def different(edge):
        (p, i), (q, j) = edge
        return rows[p][i] != rows[q][j]

    rules = sorted({tuple(sorted((pair(prev(a), prev(b)), pair(a, b))))
                    for group in inputs for a, b in itertools.combinations(group, 2)})
    dependency = defaultdict(set)
    for src, dst in rules:
        dependency[src].add(dst)
        dependency[dst].add(src)
    initial = {p for p in dependency if different(p)}
    seen = {p: None for p in initial}
    todo = deque(sorted(initial))
    while todo:
        state = todo.popleft()
        for nxt in sorted(dependency[state]):
            if nxt not in seen:
                seen[nxt] = state
                todo.append(nxt)
    independent = set(initial)
    while True:
        nxt = independent | {b for a, b in rules if a in independent} | {
            a for a, b in rules if b in independent}
        if nxt == independent:
            break
        independent = nxt
    assert independent == set(seen)
    assert not any(a == b for a, b in seen)

    graphs = defaultdict(lambda: defaultdict(set))
    for a, b in seen.keys() - initial:
        eye = rows[a[0]][a[1]]
        graphs[eye][a].add(b)
        graphs[eye][b].add(a)

    def coloring(graph, n):
        colors = {}

        def visit():
            if len(colors) == len(graph):
                return True
            node = max((x for x in graph if x not in colors),
                       key=lambda x: (len({colors[y] for y in graph[x] if y in colors}),
                                      len(graph[x]), x))
            used = {colors[y] for y in graph[node] if y in colors}
            for c in range(min(n, max(colors.values(), default=-1) + 2)):
                if c not in used:
                    colors[node] = c
                    if visit():
                        return True
                    del colors[node]
            return False

        return colors if visit() else None

    def certify(clique):
        chains = []
        for edge in itertools.combinations(clique, 2):
            chain = [pair(*edge)]
            while seen[chain[-1]] is not None:
                chain.append(seen[chain[-1]])
            assert different(chain[-1])
            chains.append(chain)
        return chains

    report = {}
    for eye, graph in sorted(graphs.items()):
        max_clique = []

        def search(chosen, remaining):
            nonlocal max_clique
            if len(chosen) > len(max_clique):
                max_clique = chosen
            while len(chosen) + len(remaining) > len(max_clique):
                node = min(remaining)
                remaining.remove(node)
                search(chosen + [node], remaining & graph[node])

        search([], set(graph))
        n = len(max_clique)
        while (colors := coloring(graph, n)) is None:
            n += 1
        assert all(colors[x] != colors[y] for x in graph for y in graph[x])
        report[eye] = dict(chromatic=n, clique=max_clique, chains=certify(max_clique),
                           edges=sum(map(len, graph.values())) // 2,
                           coloring=sorted(colors.items()))
    return dict(rules=len(rules), conflicted_eye_occurrence_pairs=len(seen) - len(initial),
                by_eye=report, maximum=max((r["chromatic"] for r in report.values()), default=1))


def binary_contexts(rows, inputs, allowed=None):
    positions = [(p, i) for p, row in rows.items() for i in range(len(row))]
    variables = {pos: i for i, pos in enumerate(positions)
                 if allowed is None or rows[pos[0]][pos[1]] in allowed}

    def comparison(a, b):
        if rows[a[0]][a[1]] != rows[b[0]][b[1]]:
            return 0, 1
        return sum(1 << variables[x] for x in (a, b) if x in variables), 0

    pivots = {}
    for group in inputs:
        for a, b in itertools.combinations(group, 2):
            left, lbit = comparison((a[0], a[1] - 1), (b[0], b[1] - 1))
            right, rbit = comparison(a, b)
            mask, bit = left ^ right, lbit ^ rbit
            while mask:
                lead = mask.bit_length() - 1
                if lead not in pivots:
                    pivots[lead] = (mask, bit)
                    break
                other, value = pivots[lead]
                mask, bit = mask ^ other, bit ^ value
            if not mask and bit:
                return dict(feasible=False, rank_before_conflict=len(pivots))

    values = 0
    for lead, (mask, bit) in sorted(pivots.items()):
        if ((values & mask).bit_count() & 1) != bit:
            values |= 1 << lead

    states = {x: (rows[x[0]][x[1]], (values >> variables[x]) & 1 if x in variables else 0)
              for x in positions}
    for group in inputs:
        edges = {(states[p, i - 1], states[p, i]) for p, i in group}
        assert len(edges) == len({x for x, _ in edges}) == len({y for _, y in edges})
    return dict(feasible=True, rank=len(pivots), contexts=len(set(states.values())),
                second_context_positions=[x for x in positions if states[x][1]])


def evaluate(rows, inputs):
    result = bounds(rows, inputs)
    necessary = {eye for eye, graph in result["by_eye"].items() if graph["chromatic"] >= 2}
    result["binary_necessary_eyes"] = binary_contexts(rows, inputs, necessary)
    result["binary_unrestricted"] = binary_contexts(rows, inputs)
    return result

def control():
    # One input swaps (context, eye 0) with (context, eye context + 1).
    transition = {(c, eye): (c, (c + 1 if eye == 0 else 0) if eye in (0, c + 1) else eye)
                  for c in range(3) for eye in range(4)}
    assert len(set(transition.values())) == len(transition)
    rows = {str(c): [0, transition[c, 0][1]] for c in range(3)}
    result = bounds(rows, ((("0", 1), ("1", 1), ("2", 1)),))
    assert result["maximum"] == 3 and len(result["by_eye"][0]["clique"]) == 3
    assert not binary_contexts(rows, ((("0", 1), ("1", 1), ("2", 1)),))["feasible"]
    assert binary_contexts({p: rows[p] for p in ("0", "1")}, ((("0", 1), ("1", 1)),))["feasible"]
    return result


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = {}
    for trim in (0, 1):
        regular = [[(a, i + k), (b, j + k)]
                   for a, i, b, j, n in WINDOWS for k in range(trim, n)]
        cases[f"windows_{trim}"] = partition(regular)
        for gaps in itertools.product((11, 12), repeat=2):
            for name, offsets in (("full", range(24)), ("repeat", REPEATS)):
                caboose = [[(p, i + k + 2 * (c >= 2 and k >= gaps[c - 2]))
                            for c, (p, i) in enumerate(COPIES)] for k in offsets]
                cases[f"{trim}_{name}_{gaps}"] = partition(regular + caboose)
                if trim == 0:
                    cases[f"caboose_{name}_{gaps}"] = partition(caboose)
    unique = {}
    for name, p in cases.items():
        unique.setdefault(p, []).append(name)
    assert len(unique) <= 20
    records = [dict(cases=names, **evaluate(rows, p)) for p, names in unique.items()]
    receipt = dict(hashes={p.name: digest(p) for p in (SOURCE, Path(__file__), HERE / "PLAN.md")},
                   coordinates="zero-based header-inclusive destination positions",
                   windows=WINDOWS, copies=COPIES, repeat_offsets=REPEATS,
                   planted=control(), results=records)
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    for r in records:
        print(r["cases"], r["maximum"], r["conflicted_eye_occurrence_pairs"], r["binary_necessary_eyes"].get("contexts"), r["binary_unrestricted"].get("contexts"))


if __name__ == "__main__":
    main()

