import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "experiments/keyed_digit_buckets/size_orbits.json"
BRIDGE = ROOT / "experiments/last_eye_bucket_crossings/result.json"
CAP = 25


def sha(data):
    return hashlib.sha256(data).hexdigest()


def map_from(full, spec, trim):
    p, a, q, b, n = spec
    pairs = list(zip(full[p][a + trim:a + n], full[q][b + trim:b + n], strict=True))
    table = dict(pairs)
    assert len(table) == len(set(table.values())) and all(table[x] == y for x, y in pairs)
    return table


def focus(maps, labels):
    parts = {x: {x} for x in labels}
    for table in maps:
        for x, y in table.items():
            a, b = parts[x], parts[y]
            if a is not b:
                union = a | b
                for label in union:
                    parts[label] = union
    return sorted(max(parts.values(), key=lambda s: (len(s), -min(s))))


def pair_components(maps, visible):
    labels = set(visible)
    tables = [{x: y for x, y in action.items() if x in labels} for action in maps]
    cases = list(itertools.combinations(visible, 2))
    parents = {p: p for p in cases}
    def root(pair):
        while parents[pair] != pair:
            parents[pair] = parents[parents[pair]]
            pair = parents[pair]
        return pair
    for table in tables:
        for x, y in itertools.combinations(sorted(table), 2):
            uv = tuple(sorted((table[x], table[y])))
            parents[root((x, y))] = root(uv)
    grouped = defaultdict(list)
    for p in cases:
        grouped[root(p)].append(p)
    return list(grouped.values()), tables


def expand(visible, degrees, by_pair, seed):
    groups = {label: [label] for label in visible}
    waiting = [seed]
    started = {seed}
    while waiting:
        orbit = degrees[waiting.pop()]
        for a, b in orbit:
            first, second = groups[a], groups[b]
            if first is second:
                continue
            joint = first + second
            if len(joint) > CAP:
                return sorted(joint)
            for x in first:
                for y in second:
                    j = by_pair[tuple(sorted((x, y)))]
                    if j not in started:
                        started.add(j)
                        waiting.append(j)
            for x in joint:
                groups[x] = joint
    return None


def find_clique(neighbors, size):
    def search(available, selected):
        if len(selected) == size:
            return selected
        while len(available) + len(selected) >= size:
            x = min(available)
            available.remove(x)
            found = search(available & neighbors[x], [*selected, x])
            if found:
                return found
        return None
    return search(set(neighbors), [])


def run(maps, labels):
    visible = focus(maps, labels)
    if len(visible) <= 50:
        return {"component": visible, "forbidden": 0, "clique": None}
    orbits, _ = pair_components(maps, visible)
    by_pair = {p: i for i, orbit in enumerate(orbits) for p in orbit}
    edges = {x: set() for x in visible}
    rejected = {}
    for i, orbit in enumerate(orbits):
        if len(orbit) < 2:
            continue
        over = expand(visible, orbits, by_pair, i)
        if over:
            rejected[i] = over
            for x, y in orbit:
                edges[x].add(y)
                edges[y].add(x)
    result = find_clique(edges, 6)
    certs = [[a, b, rejected[by_pair[a, b]]] for a, b in itertools.combinations(result, 2)] if result else []
    return {"component": visible, "forbidden": sum(map(len, edges.values())) // 2, "clique": result,
            "oversized_groups": certs}


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    old_bytes, bridge_bytes = SOURCE.read_bytes(), BRIDGE.read_bytes()
    old, bridge = map(json.loads, (old_bytes, bridge_bytes))
    assert old["corpus_sha256"] == bridge["corpus_sha256"] == sha(raw)
    specifications = [*old["spans"], bridge["target"]["deranged"]["any"][1][0][:5]]
    all_results = {}
    for trim in (0, 1):
        maps = [map_from(full, spec, trim) for spec in specifications]
        base = tuple((0, 1, 2, 4))
        core = [maps[i] for i in base]
        scopes = {
            "core": run(core, range(83)),
            "nine": run(maps, range(83)),
            "core_subsets": [[selected, run([maps[i] for i in selected], range(83))]
                             for n in range(1, 4) for selected in itertools.combinations(base, n)]
        }
        deletion = []
        for i, table in enumerate(core):
            for symbol, image in table.items():
                altered = [dict(f) for f in core]
                del altered[i][symbol]
                sample = run(altered, range(83))
                deletion.append([base[i], symbol, image, sample])
        scopes["edge_deletions"] = deletion
        all_results[trim] = scopes
        print(trim, scopes["core"]["clique"], len(scopes["core"]["component"]),
              "proper subpolicies", [used for used, row in scopes["core_subsets"] if row["clique"]],
              "deletions certified", sum(bool(row["clique"]) for *_, row in deletion), "/", len(deletion),
              flush=True)
    controls = []
    for dims in ((4, 4, 5), (4, 5, 5), (5, 5, 5)):
        coords = list(itertools.product(*(range(n) for n in dims)))
        inverse = {p: i for i, p in enumerate(coords)}
        sample = []
        for axis, modulus in enumerate(dims):
            sample.append({c: inverse[p[:axis] + ((p[axis] + 1) % modulus,) + p[axis + 1:]]
                           for c, p in enumerate(coords)})
        check = run(sample, range(len(coords)))
        assert len(check["component"]) == len(coords) and not check["clique"]
        controls.append([dims, check])
    report = {"corpus_sha256": sha(raw), "source_sha256": sha(Path(__file__).read_bytes()),
              "prior_sha256": sha(old_bytes), "bridge_sha256": sha(bridge_bytes),
              "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True,
              "spans": specifications, "results": all_results, "controls": controls}
    (HERE / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
