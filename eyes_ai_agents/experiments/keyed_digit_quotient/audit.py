import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
PAIRS = list(itertools.combinations(range(Q), 2))


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def pair_graph(maps):
    adjacency = {pair: set() for pair in PAIRS}
    for table in maps:
        for a, b in itertools.combinations(sorted(table), 2):
            dst = tuple(sorted((table[a], table[b])))
            adjacency[a, b].add(dst)
            adjacency[dst].add((a, b))
    pending = set(PAIRS)
    components = []
    for edge in PAIRS:
        if edge not in pending:
            continue
        found = {edge}
        queue = [edge]
        while queue:
            new = adjacency[queue.pop()] - found
            queue.extend(sorted(new))
            found |= new
        components.append(found)
        pending -= found
    return components


def label_partition(groups):
    labels = [set() for _ in range(Q)]
    for x, y in groups:
        labels[x].add(y)
        labels[y].add(x)
    todo = set(range(Q))
    blocks = []
    while todo:
        group = {min(todo)}
        queue = list(group)
        while queue:
            new = labels[queue.pop()] - group
            group |= new
            queue.extend(new)
        todo -= group
        blocks.append(group)
    return blocks


def impossible(seed, previous, orbits, orbit_ids, inventory):
    selected = {seed}
    cap = max(inventory)
    while True:
        if selected & previous:
            return True
        grouped = label_partition(set().union(*(orbits[i] for i in selected)))
        if max(map(len, grouped)) > cap:
            return True
        if any(sum(len(block) > s for block in grouped) > sum(n for k, n in inventory.items() if k > s)
               for s in range(cap // 2, cap)):
            return True
        updated = {orbit_ids[pair] for block in grouped for pair in itertools.combinations(sorted(block), 2)}
        if updated == selected:
            return False
        assert selected < updated
        selected = updated


def minimum_from_masks(allowed, clauses, expected):
    # Brute force shows that each disjoint component needs its claimed
    # number of changes, without importing the producer's recurrence.
    for size in range(expected + 1):
        for locations in itertools.combinations(allowed, size):
            changed = set(locations)
            if all(changed.intersection(clause) for clause in clauses):
                return size
    raise AssertionError("Missing claimed minimum")


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    panels = json.loads(raw)["full"]
    source = {name: (HERE / name).read_bytes() for name in ("result.json", "reduction.json", "packing_bound.json")}
    base, reduction, bound = (json.loads(payload) for payload in source.values())
    assert base["corpus_sha256"] == reduction["corpus_sha256"] == bound["corpus_sha256"] == sha(raw)
    assert base["source_sha256"] == reduction["helper_sha256"] == sha((HERE / "run.py").read_bytes())
    assert reduction["source_sha256"] == sha((HERE / "reduction.py").read_bytes())
    assert bound["source_sha256"] == sha((HERE / "packing_bound.py").read_bytes())
    assert bound["conflicts_source_sha256"] == sha((HERE / "distance.py").read_bytes())
    assert bound["reduction_sha256"] == sha(source["reduction.json"])
    all_maps = {}
    for trim in (0, 1):
        maps = []
        for p, i, q, j, n in base["spans"]:
            pairs = list(zip(panels[p][i + trim:i + n], panels[q][j + trim:j + n], strict=True))
            table = dict(pairs)
            assert len(table) == len(set(table.values())) and all(table[x] == y for x, y in pairs)
            maps.append(table)
        all_maps[trim] = maps
    entries = []
    for drop, rep in zip(reduction["results"], bound["results"], strict=True):
        axis, trim = drop["axis"], drop["trim"]
        assert (axis, trim) == (rep["axis"], rep["trim"])
        maps = all_maps[trim]
        orbits = pair_graph(maps)
        ids = {p: i for i, group in enumerate(orbits) for p in group}
        fields = [(c // 25, c // 5 % 5, c % 5) for c in range(Q)]
        tags = [field[:axis] + field[axis + 1:] for field in fields]
        inventory = Counter(Counter(tags).values())
        previous = set()
        for round_ in drop["rounds"]:
            assert previous.isdisjoint(round_)
            for proof in round_:
                assert impossible(proof, previous, orbits, ids, inventory)
            previous.update(round_)
        assert previous == set(drop["excluded"])
        mapped_conflicts = set()
        for table in maps:
            for x, y in itertools.combinations(table, 2):
                u, v = table[x], table[y]
                if (tags[x] == tags[y]) != (tags[u] == tags[v]):
                    mapped_conflicts.add(frozenset((x, y, u, v)))
        charged = set()
        total = 0
        for labels, clauses, claim in rep["certificates"]:
            assert charged.isdisjoint(labels)
            assert len(labels) <= 16
            charged.update(labels)
            for clause in clauses:
                assert set(clause) <= set(labels)
                if frozenset(clause) not in mapped_conflicts:
                    x, y = clause
                    assert tags[x] == tags[y] and ids[tuple(sorted(clause))] in previous
            assert minimum_from_masks(labels, clauses, claim) == claim
            total += claim
        assert total == rep["lower_bound"]
        entries.append([axis, trim, len(previous), total])
    for axis, maps, groups, status in base["controls"]:
        coords = [(c // 25, c // 5 % 5, c % 5) for c in range(Q)]
        shape = Counter(Counter(v[:axis] + v[axis + 1:] for v in coords).values())
        assert status and Counter(map(len, groups)) == shape
        idx = {label: i for i, group in enumerate(groups) for label in group}
        assert set(idx) == set(range(Q))
        for record in maps:
            action = {int(label): out for label, out in record.items()}
            assert all((idx[x] == idx[y]) == (idx[action[x]] == idx[action[y]])
                       for x, y in itertools.combinations(action, 2))
    result = {"corpus_sha256": sha(raw), "audit_code_sha256": sha(Path(__file__).read_bytes()),
              "inputs_sha256": {name: sha(payload) for name, payload in source.items()},
              "independent_orbit_and_disjoint_bound_checks": entries,
              "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("PASS", entries)


if __name__ == "__main__":
    main()
