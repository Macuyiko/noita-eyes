import hashlib
import itertools
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PERMS = list(itertools.permutations(range(3)))
IDENTITY = (0, 1, 2)


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def chart_image(sequence):
    aliases = []
    for change in PERMS:
        remapped = []
        for move in sequence:
            row = [None] * 3
            for i, j in enumerate(move):
                row[change[i]] = change[j]
            remapped.append(tuple(row))
        aliases.append(tuple(remapped))
    return min(aliases)


def relations(maps, moves):
    arcs = defaultdict(set)
    for f, permutation in zip(maps, moves, strict=True):
        for x, y in itertools.combinations(sorted(f), 2):
            w, z = sorted((f[x], f[y]))
            for i, j in enumerate(permutation):
                old, new = (i, x, y), (j, w, z)
                arcs[old].add(new)
                arcs[new].add(old)
    room, index, groups = set(arcs), {}, []
    while room:
        seed = room.pop()
        reached = {seed}
        walking = [seed]
        while walking:
            fresh = arcs[walking.pop()] - reached
            reached |= fresh
            walking.extend(fresh)
        for p in reached:
            index[p] = len(groups)
        groups.append(reached)
        room -= reached
    return index, groups


def forced_overflow(labels, graph, signatures, seed):
    known = [dict((c, {c}) for c in labels) for _ in range(3)]
    work = [seed]
    seen = {seed}
    while work:
        layer = work.pop()
        for axis, a, b in signatures[layer]:
            row = known[axis]
            left, right = row[a], row[b]
            if left == right:
                continue
            union = left | right
            if len(union) > 25:
                return True
            for u, v in itertools.product(left, right):
                j = graph.get((axis, min(u, v), max(u, v)))
                if j is not None and j not in seen:
                    seen.add(j)
                    work.append(j)
            for c in union:
                row[c] = union
    return False


def check(job):
    maps, moves, component, axis, chosen = job
    assert len(chosen) == len(set(chosen)) == 6 and set(chosen) <= set(component)
    reduced = [{x: y for x, y in f.items() if x in component} for f in maps]
    assert all(y in component for f in reduced for y in f.values())
    orbit, forms = relations(reduced, moves)
    seeds = {orbit[axis, *p] for p in itertools.combinations(sorted(chosen), 2)}
    assert all(forced_overflow(component, orbit, forms, seed) for seed in seeds)
    return len(seeds)


def largest(maps):
    arcs = [set() for _ in range(83)]
    for f in maps:
        for a, b in f.items():
            arcs[a].add(b)
            arcs[b].add(a)
    left = set(range(83))
    result = []
    while left:
        first = min(left)
        current = {first}
        queue = [first]
        while queue:
            unseen = arcs[queue.pop()] - current
            current |= unseen
            queue.extend(unseen)
        left -= current
        result.append(sorted(current))
    return max(result, key=lambda row: (len(row), -min(row)))


def main():
    art = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(art)["full"]
    full_raw = (HERE / "result.json").read_bytes()
    swap_raw = (HERE / "axis_swaps.json").read_bytes()
    data, swaps = map(json.loads, (full_raw, swap_raw))
    assert data["corpus_sha256"] == swaps["corpus_sha256"] == sha(art)
    assert swaps["prior_sha256"] == sha(full_raw)
    assert swaps["code_sha256"] == sha((HERE / "axis_swaps.py").read_bytes())
    assert data["source_sha256"] == sha((HERE / "run.py").read_bytes())
    order = swaps["order"]
    assert order[:5] == [0, 1, 2, 4, 3]
    tasks = []
    stats = {}
    for trim in (0, 1):
        maps = []
        for p, i, q, j, n in data["spans"]:
            facts = list(zip(rows[p][i + trim:i + n], rows[q][j + trim:j + n], strict=True))
            table = dict(facts)
            assert len(table) == len(set(table.values())) and all(table[x] == y for x, y in facts)
            maps.append(table)
        rec = data["results"][str(trim)]
        for selected, claimed in (([maps[i] for i in order[:4]], rec["core"]), (maps, rec["nine"])):
            assert largest(selected) == claimed["component"]
            assert len(claimed["component"]) > 50
            tasks.append((selected, [IDENTITY] * len(selected), claimed["component"], 0, claimed["clique"]))
        for index, x, y, result in rec["edge_deletions"]:
            altered = [dict(maps[k]) for k in order[:4]]
            assert altered[order.index(index)].pop(x) == y
            assert largest(altered) == result["component"]
            if result["clique"]:
                tasks.append((altered, [IDENTITY] * 4, result["component"], 0, result["clique"]))
        present = {chart_image(moves) for moves in itertools.product(PERMS, repeat=4)}
        counts = []
        for stage in swaps["results"][str(trim)]:
            selected = [maps[i] for i in order[:stage["count"]]]
            component = largest(selected)
            entries = [(tuple(map(tuple, moves)), axis, clique) for moves, axis, clique in stage["records"]]
            assert len(entries) == len(present) == stage["total"]
            assert {m for m, _, _ in entries} == present
            remaining = []
            for moves, axis, clique in entries:
                if clique is None:
                    assert axis is None
                    remaining.append(moves)
                else:
                    tasks.append((selected, moves, component, axis, clique))
            assert len(remaining) == stage["retained"]
            counts.append([stage["total"], stage["retained"]])
            present = {chart_image((*moves, step)) for moves in remaining for step in PERMS}
        assert not present
        stats[trim] = counts
    with ProcessPoolExecutor(max_workers=8) as pool:
        audited = list(pool.map(check, tasks, chunksize=8))
    report = {"corpus_sha256": sha(art), "result_sha256": sha(full_raw), "axis_sha256": sha(swap_raw),
              "source_sha256": sha(Path(__file__).read_bytes()),
              "certified_cliques": len(audited), "distinct_pair_proofs_checked": sum(audited),
              "axis_case_sizes": stats, "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("PASS:", len(audited), "cliques;", sum(audited), "forced overflow checks", stats)


if __name__ == "__main__":
    main()
