import hashlib
import itertools
import json
from collections import defaultdict, deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PREVIOUS = HERE.parent / "landing_skip_permutation_modes"
SOURCES = HERE.parent / "suffix_ring_landing_skip/sources.json"
POLICY = HERE.parent / "suffix_ring_all_inside/result.json"
LABELS = range(83)


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plant_support(source):
    ring = source["ring"]
    return [sorted(ring[(ring.index(a) + code) % len(ring)] for code in source["codes"])
            for a in LABELS]


def required(triple, support):
    a, b, c = triple
    if c in support[a]:
        return [(a, c)]
    assert b in support[a] and c in support[b]
    return [(a, b), (b, c)]


def conflicts(support):
    for b in LABELS:
        out = [(b, c) for c in sorted(support[b])]
        into = [(a, b) for a in LABELS if b in support[a]]
        yield from ((a, c, "source") for a, c in itertools.combinations(out, 2))
        yield from ((a, c, "target") for a, c in itertools.combinations(into, 2))
        for a, _ in into:
            if a != b:
                for _, c in out:
                    if c in support[a]:
                        yield (a, b), (b, c), "shortcut"


def components(classes, support):
    members = [(a, b) for a in LABELS for b in sorted(support[a])]
    sources = defaultdict(list)
    targets = []
    for i, group in enumerate(classes):
        edges = sorted({edge for triple in group for edge in required(triple, support)})
        for edge in edges:
            sources[edge].append(i)
        targets.append(edges)
    identities = {}
    groups = []
    for e in members:
        if e in identities:
            continue
        graph = {e: None}
        queue = deque([e])
        seen = set()
        while queue:
            edge = queue.popleft()
            for index in sources[edge]:
                if index in seen:
                    continue
                seen.add(index)
                for neighbor in targets[index]:
                    if neighbor not in graph:
                        graph[neighbor] = (edge, index)
                        queue.append(neighbor)
        identities.update((item, len(groups)) for item in graph)
        groups.append(graph)
    return groups, identities


def connection(graph, left, right):
    def root_path(edge):
        edges = []
        while graph[edge] is not None:
            upstream, group = graph[edge]
            edges.append((edge, group, upstream))
            edge = upstream
        return edges

    return root_path(left) + [(c, group, a) for a, group, c in reversed(root_path(right))]


def matching(allowed):
    partners = {}

    def augment(a, checked):
        for c in allowed[a]:
            if c in checked:
                continue
            checked.add(c)
            if c not in partners or augment(partners[c], checked):
                partners[c] = a
                return True
        return False

    for a in allowed:
        reached = set()
        if not augment(a, reached):
            hall = sorted({a, *(partners[c] for c in reached)})
            assert len(hall) == len(reached) + 1
            assert reached == {c for a in hall for c in allowed[a]}
            return dict(left=hall, right=sorted(reached))
    return None


def hall_checks(support, identities):
    failures = []
    for b in LABELS:
        into = [a for a in LABELS if b in support[a]]
        out = sorted(support[b])
        allowed = {a: [c for c in out if a == b or c not in support[a]] for a in into}
        if (witness := matching(allowed)) is not None:
            failures.append(dict(middle=b, forced=False, **witness))
        incoming_comp = {identities[a, b]: a for a in into}
        outgoing_comp = {identities[b, c]: c for c in out}
        if len(incoming_comp) < len(into) or len(outgoing_comp) < len(out):
            continue
        forced = {incoming_comp[g]: outgoing_comp[g] for g in incoming_comp.keys() & outgoing_comp.keys()}
        reserved = set(forced.values())
        restricted = {a: [c for c in cs if (forced[a] == c if a in forced else c not in reserved)]
                      for a, cs in allowed.items()}
        if (witness := matching(restricted)) is not None:
            failures.append(dict(middle=b, forced=True, pairings=forced, **witness))
    return failures


def inspect(classes, support, keep_graph):
    parts, identities = components(classes, support)
    counts = defaultdict(int)
    examples = {}
    exclusions = set()
    for left, right, kind in conflicts(support):
        i, j = identities[left], identities[right]
        if i == j:
            counts[kind] += 1
            if kind not in examples:
                examples[kind] = dict(edges=[left, right], path=connection(parts[i], left, right))
        elif keep_graph:
            exclusions.add((min(i,j), max(i,j)))
    hall = hall_checks(support, identities)
    result = dict(components=len(parts), groups_with_multiple_edges=sum(len(g)>1 for g in parts),
                  conflicts=dict(counts), examples=examples, hall=hall)
    return result, parts, identities, exclusions


def cases():
    sources = read(SOURCES)
    projections = read(PREVIOUS/"support.json")["cases"]
    base = read(PREVIOUS/"result.json")["cases"]
    for i, source in enumerate(sources):
        yield f"plant{i}_true", base[i]["cases"][1]["classes"], plant_support(source), source
        yield f"plant{i}_projected", base[i]["cases"][1]["classes"], projections[i]["support"], None
    for i in (2, 3):
        spec = projections[i]
        yield f"eyes{spec['k']}", base[2]["cases"][1]["classes"], spec["support"], None


def main():
    output = []
    for name, classes, rows, _ in cases():
        support = list(map(set, rows))
        degree = len(rows[0])
        assert all(len(row) == degree for row in support)
        assert all(sum(b in row for row in support) == degree for b in LABELS)
        record, _, _, _ = inspect(classes, support, False)
        record.update(name=name, degree=degree, support=rows)
        print(name, degree, record["components"], record["conflicts"], len(record["hall"]), flush=True)
        output.append(record)
    inputs = (CORPUS, SOURCES, POLICY, PREVIOUS/"result.json", PREVIOUS/"support.json",
              HERE/"PLAN.md", Path(__file__))
    with (HERE/"local.json").open("x", encoding="utf-8") as handle:
        json.dump(dict(cases=output, hashes={p.relative_to(ROOT).as_posix(): sha(p) for p in inputs}),
                  handle, separators=(",", ":"))


if __name__ == "__main__":
    main()
