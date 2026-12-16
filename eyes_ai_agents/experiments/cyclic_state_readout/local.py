import itertools
import json
import random
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, digest
from selected import policies

MOD = 83
ALL = (1 << MOD) - 1
CAP = 1000
INV = [0] + [pow(i, -1, MOD) for i in range(1, MOD)]


def items(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def normal(group):
    return min(tuple(sorted((v-x)*INV[(y-x) % MOD] % MOD for v in group))
               for x, y in itertools.permutations(group, 2))


def types(k):
    return sorted({normal((0, 1, *rest))
                   for rest in itertools.combinations(range(2, MOD), k-2)})


def mask(xs):
    return sum(1 << x for x in set(xs))


def rotate(bits, offset):
    return ((bits << offset) | (bits >> (MOD-offset))) & ALL


def host(group):
    diffs = mask((x-y) % MOD for x in group for y in group)
    sizes = [1]
    ball = 1
    for _ in range(6):
        expansion = 0
        for d in items(diffs):
            expansion |= rotate(ball, d)
        ball = expansion
        sizes.append(ball.bit_count())
    translated = [rotate(mask(group), i) for i in range(MOD)]
    starts = [mask(i for i, s in enumerate(translated) if (s >> x) & 1)
              for x in range(MOD)]
    return diffs, sizes, translated, starts


def graph_data(groups):
    neighbors = defaultdict(set)
    for g in groups:
        for x in g:
            neighbors[x].update(set(g)-{x})
    balls = [0] * 7
    for x in neighbors:
        reached, fresh = {x}, {x}
        for k in range(1, 7):
            fresh = {y for z in fresh for y in neighbors[z]} - reached
            reached |= fresh
            balls[k] = max(balls[k], len(reached))
    anchors = sorted(neighbors, key=lambda x: (-len(neighbors[x]), x))[:6]
    locals = []
    for x in anchors:
        labels = {x} | neighbors[x]
        subsets = {tuple(sorted(set(g) & labels)) for g in groups}
        subsets = sorted((g for g in subsets if len(g) >= 2), key=lambda a: (-len(a), a))
        maximal = []
        for g in subsets:
            if not any(set(g) <= set(h) for h in maximal):
                maximal.append(g)
        locals.append((x, sorted(labels), maximal))
    return balls, locals


def embed(spec, h):
    center, labels, groups = spec
    diffs, _, translates, contains = h
    if len(labels) > diffs.bit_count():
        return "infeasible", 0, None
    touching = defaultdict(list)
    start = [contains[0] if center in g else ALL for g in groups]
    for j, g in enumerate(groups):
        for v in g:
            touching[v].append(j)
    assigned = {center: 0}
    nodes = 0
    limited = False
    cover_cache = {}

    def cover(bits):
        if bits not in cover_cache:
            result = 0
            for i in items(bits):
                result |= translates[i]
            cover_cache[bits] = result
        return cover_cache[bits]

    def search(free, avail, used):
        nonlocal nodes, limited
        if nodes == CAP:
            limited = True
            return None
        nodes += 1
        if not free:
            return dict(assigned)
        best = None
        for x in free:
            domain = diffs & ~used
            for j in touching[x]:
                domain &= cover(avail[j])
            if not domain:
                return None
            candidate = domain.bit_count(), -len(touching[x]), x, domain
            if best is None or candidate < best:
                best = candidate
        _, _, x, domain = best
        rest = [y for y in free if y != x]
        for v in items(domain):
            opts = avail.copy()
            for j in touching[x]:
                opts[j] &= contains[v]
                assert opts[j]
            assigned[x] = v
            key = search(rest, opts, used | 1 << v)
            if key is not None or limited:
                return key
            del assigned[x]
        return None

    key = search([x for x in labels if x != center], start, 1)
    if key is not None:
        assert len(set(key.values())) == len(labels)
        assert all(any({key[x] for x in g} <= set(items(s)) for s in translates) for g in groups)
        return "fits", nodes, key
    return "unknown" if limited else "infeasible", nodes, None


def plant():
    rng = random.Random(602)
    labels = rng.sample(range(MOD), MOD)
    offsets = (0, 1, 7, 19, 42)
    sets = [tuple(labels[(j+d) % MOD] for d in rng.sample(offsets, 4))
            for j in range(55)]
    balls, local = graph_data(sets)
    shape = normal(offsets)
    h = host(shape)
    assert all(a <= b for a, b in zip(balls[1:], h[1][1:]))
    results = [embed(x, h)[0] for x in local]
    assert set(results) == {"fits"}
    negative = [(0, 1, 2, 3), (0, 1, 4, 5), (0, 6, 7, 8), (0, 9, 10, 11), (0, 12)]
    n = graph_data(negative)[1][0]
    assert all(embed(n, host(t))[0] == "infeasible" for t in types(4))
    return dict(shape=shape, outcomes=results)


def main():
    control = plant()
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = {}
    for name, ties in policies().items():
        if name not in ("long_0", "joint_0_repeat_(11, 11)",
                        "joint_0_full_(11, 11)", "joint_0_full_(12, 12)"):
            continue
        groups = sorted({tuple(sorted({rows[p][i] for p, i in g})) for g in ties})
        cases[name] = graph_data(groups)
    outcomes = []
    for k in (4, 5):
        shapes = types(k)
        assert all(x[:2] == (0, 1) and normal(x) == x for x in shapes)
        data = {name: dict(counts=Counter(), retained=[], rejected=[]) for name in cases}
        for shape in shapes:
            h = host(shape)
            for name, (ball, locals) in cases.items():
                record = data[name]
                if any(a > b for a, b in zip(ball[1:], h[1][1:])):
                    record["counts"]["ball"] += 1
                    continue
                capped = False
                for local in locals:
                    status, nodes, _ = embed(local, h)
                    if status == "infeasible":
                        record["counts"]["local"] += 1
                        record["rejected"].append((shape, local[0], nodes))
                        break
                    capped |= status == "unknown"
                else:
                    status = "unknown" if capped else "local_fits"
                    record["counts"][status] += 1
                    record["retained"].append((shape, status))
        for name, out in data.items():
            assert sum(out["counts"].values()) == len(shapes)
            outcomes.append(dict(policy=name, offsets=k, **out))
            print(k, name, dict(out["counts"]), flush=True)
    receipt = dict(hashes={p.name: digest(p) for p in (SOURCE, Path(__file__), HERE / "LOCAL_PLAN.md")},
                  coordinates="zero-based header-inclusive output positions",
                  controls=control, results=outcomes)
    (HERE / "local.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                      encoding="utf-8")


if __name__ == "__main__":
    main()
