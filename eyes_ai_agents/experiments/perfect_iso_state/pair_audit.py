import itertools
import json
from collections import defaultdict, deque
from pathlib import Path

from tuples import COPIES, HERE, REPEATS, SOURCE, WINDOWS, digest, policies


def raw_ops(rows, trim, kind):
    specs = []
    for a, s, b, t, n in WINDOWS:
        specs.append([(a, s+k, b, t+k) for k in range(trim, n)])
    if kind == "full":
        a, i = COPIES[0]
        b, j = COPIES[1]
        specs.append([(a, i+k, b, j+k) for k in range(24)])
        blocks = (range(11), range(12, 24))
    elif kind == "repeat":
        blocks = ((0, 1, 2), (4, 5), (7, 8))
        assert all(set(b) <= set(REPEATS) for b in blocks)
    else:
        blocks = ()
    for block in blocks:
        for target in (1, 2, 3):
            a, i = COPIES[0]
            b, j = COPIES[target]
            specs.append([(a, i+k, b, j+k+(2 if target >= 2 and k >= 12 else 0))
                          for k in block])
    lookups = {}
    for i, spec in enumerate(specs, 1):
        table = {rows[a][s]: rows[b][t] for a, s, b, t in spec}
        assert len(set(table.values())) == len(table)
        lookups[i] = table
        lookups[-i] = {y:x for x, y in table.items()}
    return specs, lookups


def graph_component(rows, ties, start):
    links = defaultdict(set)
    for group in ties:
        eyes = sorted({rows[p][i] for p, i in group})
        for a, b in itertools.combinations(eyes, 2):
            links[a].add(b)
            links[b].add(a)
    discovered = {start}
    while True:
        expanded = discovered | {y for x in discovered for y in links[x]}
        if expanded == discovered:
            return discovered
        discovered = expanded


def check(rows, item):
    name = item["policy"]
    kind = "main" if name.startswith("long") else name.split("_")[2]
    trim = int(name.split("_")[1])
    specs, ops = raw_ops(rows, trim, kind)
    assert [sorted(m.items()) for i, m in ops.items() if i > 0] == [
        [tuple(e) for e in m] for m in item["maps"]]
    winner = item["bounds"]["2"]
    perm = winner["permutation"]
    seed = tuple(winner["root"][i] for i in perm)
    assert tuple(ops[4][x] for x in seed) == seed and ops[4][ops[4][51]] == 20
    first = graph_component(rows, policies()[name], seed[0])
    assert len(first) == winner["factors"][0]
    (prefix,), partners = winner["factor_witnesses"][1]
    target = {(prefix, x) for x in partners}
    paths = {seed: ()}
    todo = deque([seed])
    while todo and not target <= paths.keys():
        p, q = todo.popleft()
        for step, m in sorted(ops.items()):
            if p in m and q in m and (pair := (m[p], m[q])) not in paths:
                paths[pair] = paths[p, q]+(step,)
                todo.append(pair)
    assert target <= paths.keys()
    paths = [{"pair": pair, "word": paths[pair]} for pair in sorted(target)]
    for record in paths:
        pair = seed
        for step in record["word"]:
            pair = tuple(ops[step][x] for x in pair)
        assert pair == record["pair"]
    assert 3 * len(first) * len(paths) == winner["bound"]
    return dict(policy=name, seed=seed, bound=winner["bound"], first_orbit=sorted(first),
                second_orbit_paths=paths, raw_map_positions=specs)


def main():
    source = HERE / "tuples.json"
    result = json.loads(source.read_bytes())
    assert result["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    reports = [check(rows, item) for item in result["results"]]
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, Path(__file__), HERE / "PAIR_AUDIT_PLAN.md")},
                  coordinates="zero-based header-inclusive raw positions", reports=reports)
    (HERE / "pair_audit.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                           encoding="utf-8")
    print([(r["policy"], r["bound"], r["seed"],
            r["second_orbit_paths"][0]["pair"][0]) for r in reports])


if __name__ == "__main__":
    main()
