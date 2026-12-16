import hashlib
import itertools
import json
import runpy
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = runpy.run_path(str(HERE / "run.py"))
PERMS = tuple(itertools.permutations(range(3)))


def normal(moves):
    results = []
    for gauge in PERMS:
        undo = [gauge.index(i) for i in range(3)]
        results.append(tuple(tuple(gauge[m[undo[d]]] for d in range(3)) for m in moves))
    return min(results)


def classify(job):
    maps, vertices, moves = job
    labelset = set(vertices)
    pairs = list(itertools.combinations(vertices, 2))
    pairs_id = {p: i for i, p in enumerate(pairs)}
    n = len(pairs)
    parent = list(range(3 * n))
    def root(child):
        while child != parent[child]:
            parent[child] = parent[parent[child]]
            child = parent[child]
        return child
    for table, permutation in zip(maps, moves):
        active = sorted(labelset & table.keys())
        for x, y in itertools.combinations(active, 2):
            a = pairs_id[x, y]
            b = pairs_id[tuple(sorted((table[x], table[y])))]
            for axis, target in enumerate(permutation):
                parent[root(axis * n + a)] = root(target * n + b)
    orbits = defaultdict(list)
    for i in range(3 * n):
        orbits[root(i)].append(i)

    def implode(entries):
        groups = [{x: [x] for x in vertices} for _ in range(3)]
        seeds = {root(entries[0])}
        work = [entries]
        while work:
            for j in work.pop():
                axis, pair_index = divmod(j, n)
                x, y = pairs[pair_index]
                members = groups[axis]
                A, B = members[x], members[y]
                if A is B:
                    continue
                merged = A + B
                if len(merged) > 25:
                    return True
                for a in A:
                    for b in B:
                        k = root(axis * n + pairs_id[min(a, b), max(a, b)])
                        if k not in seeds:
                            seeds.add(k)
                            work.append(orbits[k])
                for c in merged:
                    members[c] = merged
        return False

    incompatible = [{x: set() for x in vertices} for _ in range(3)]
    for entries in sorted(orbits.values(), key=len, reverse=True):
        if len(entries) == 1 or not implode(entries):
            continue
        for value in entries:
            axis, i = divmod(value, n)
            a, b = pairs[i]
            incompatible[axis][a].add(b)
            incompatible[axis][b].add(a)
    for axis, possible in enumerate(incompatible):
        if clique := BASE["find_clique"](possible, 6):
            return [moves, axis, clique]
    return [moves, None, None]


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    prior = (HERE / "result.json").read_bytes()
    known = json.loads(prior)
    assert known["corpus_sha256"] == BASE["sha"](raw)
    initial = [moves for moves in itertools.product(PERMS, repeat=4) if moves == normal(moves)]
    points = list(itertools.product(range(5), repeat=3))
    point_id = {p: i for i, p in enumerate(points)}
    synthetic = [{i: point_id[p[:d] + ((p[d] + 1) % 5,) + p[d + 1:]] for i, p in enumerate(points)}
                 for d in range(3)]
    synthetic.append({i: point_id[(p[2], p[0], p[1])] for i, p in enumerate(points)})
    control_moves = ((0, 1, 2),) * 3 + ((1, 2, 0),)
    control = classify((synthetic, list(range(125)), control_moves))
    assert control[2] is None
    domains = {}
    order = (0, 1, 2, 4, 3, 5, 6, 7)
    for trim in (0, 1):
        proposals = initial
        passes = []
        with ProcessPoolExecutor(max_workers=8) as pool:
            for count in range(4, len(order) + 1):
                if len(proposals) > 20000:
                    passes.append({"count": count, "status": "capped_before_stage", "total": len(proposals)})
                    break
                maps = [BASE["map_from"](full, known["spans"][i], trim) for i in order[:count]]
                vertices = BASE["focus"](maps, range(83))
                checked = list(pool.map(classify, ((maps, vertices, choice) for choice in proposals), chunksize=6))
                alive = [v[0] for v in checked if v[2] is None]
                passes.append({"count": count, "status": "complete", "total": len(proposals),
                               "retained": len(alive), "records": checked})
                print(trim, count, len(checked), len(alive), flush=True)
                if not alive:
                    break
                proposals = sorted({normal((*moves, new)) for moves in alive for new in PERMS})
        domains[trim] = passes
    audit = {"corpus_sha256": hashlib.sha256(raw).hexdigest(),
             "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             "prior_sha256": hashlib.sha256(prior).hexdigest(),
             "prior_exposure": True, "order": order, "representatives_at_four": len(initial), "results": domains,
             "transitive_axis_swap_control": control,
             "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "axis_swaps.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
