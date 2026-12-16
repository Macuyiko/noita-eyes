import itertools
import json
import math
import sys
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, WINDOWS, digest
from selected import COPIES, REPEATS, policies

CAP = 100000


def map_pair(left, right):
    edges = list(zip(left, right, strict=True))
    out = dict(edges)
    assert all(out[x] == y for x, y in edges) and len(out) == len(set(out.values()))
    return out


def positions(rows, i, offsets):
    p, start = COPIES[i]
    # Common normalized positions outside both candidate W1 gaps.
    assert not any(i >= 2 and t == 11 for t in offsets)
    return [rows[p][start+t+2*(i >= 2 and t >= 12)] for t in offsets]


def maps(rows, trim, kind):
    ops = [map_pair(rows[a][s+trim:s+n], rows[b][t+trim:t+n])
           for a, s, b, t, n in WINDOWS]
    if kind == "full":
        blocks = [range(0, 11), range(12, 24)]
        ops.append(map_pair(positions(rows, 0, range(24)), positions(rows, 1, range(24))))
    elif kind == "repeat":
        blocks = []
        for _, values in itertools.groupby(enumerate(REPEATS), key=lambda p: p[1]-p[0]):
            group = [v for _, v in values]
            if len(group) >= 2:
                blocks.append(group)
    else:
        blocks = []
    for block in blocks:
        for i in range(1, 4):
            ops.append(map_pair(positions(rows, 0, block), positions(rows, i, block)))
    return ops


def orbit(seed, ops, audit=False):
    reached = {seed}
    queue = deque([seed])
    while queue:
        x = queue.pop() if audit else queue.popleft()
        for m in ops:
            values = tuple(m.get(a, -1) for a in x)
            if -1 in values or values in reached:
                continue
            if len(reached) == CAP:
                return reached, True
            reached.add(values)
            queue.append(values)
    return reached, False


def factors(reached, permutation, sizes):
    result = [max(sizes[t[permutation[0]]] for t in reached)]
    witnesses = [None]
    for j in range(1, len(permutation)):
        grouped = defaultdict(set)
        for row in reached:
            prev = tuple(row[i] for i in permutation[:j])
            grouped[prev].add(row[permutation[j]])
        prefix = max(grouped, key=lambda p: (len(grouped[p]), p))
        next_values = sorted(grouped[prefix])
        result.append(len(next_values))
        witnesses.append([prefix, next_values])
    return result, witnesses


def scan(ops, fixed, sizes, order, max_tuple):
    both = ops + [{y:x for x, y in m.items()} for m in ops]
    best_by_size = {}
    for k in range(1, max_tuple+1):
        best = None
        capped_roots = 0
        for root in itertools.combinations(sorted(fixed), k):
            reached, capped = orbit(root, both)
            capped_roots += capped
            for perm in itertools.permutations(range(k)):
                lower, witnesses = factors(reached, perm, sizes)
                bound = math.prod(lower)*order
                if best is None or bound > best["bound"]:
                    best = dict(bound=bound, root=root, orbit_witness_count=len(reached),
                                permutation=perm, factors=lower, factor_witnesses=witnesses,
                                capped=capped)
        assert best
        independent, capped = orbit(best["root"], list(reversed(both)), audit=True)
        if not capped and not best["capped"]:
            assert len(independent) == best["orbit_witness_count"]
            lower, witnesses = factors(independent, best["permutation"], sizes)
            assert lower == best["factors"] and witnesses == best["factor_witnesses"]
        best_by_size[k] = dict(capped_roots=capped_roots, **best)
    return best_by_size


def sizes_for(rows, ties):
    links = {x: {x} for x in range(83)}
    for group in ties:
        s = set(rows[p][i] for p, i in group)
        for x in s:
            links[x].update(s)
    out = {}
    for x in links:
        if x in out:
            continue
        reached, pending = {x}, [x]
        while pending:
            y = pending.pop()
            missing = links[y]-reached
            reached.update(missing)
            pending.extend(missing)
        for y in reached:
            out[y] = len(reached)
    return out


def plant():
    swap = {0:1, 1:0, 2:2, 3:3}
    cycle = {0:1, 1:2, 2:3, 3:0}
    r = scan([swap, cycle], (2, 3), {x:4 for x in range(4)}, 2, 2)
    assert r[2]["bound"] == 24 and r[2]["factors"] == [4, 3]
    return r[2]


def main():
    reference = HERE / "result.json"
    n604 = json.loads(reference.read_bytes())
    assert n604["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = policies()
    output = []
    for trim in range(2):
        baseline = next(x for x in n604["results"] if x["policy"] == f"long_{trim}")
        for kind, label in (("main", f"long_{trim}"),
                            ("repeat", f"joint_{trim}_repeat_(11, 11)"),
                            ("full", f"joint_{trim}_full_(11, 11)")):
            case = next(x for x in n604["results"] if x["policy"] == label)
            fixed = [x for x in baseline["fixed"] if x in case["component"]]
            assert len(fixed) == (8 if kind == "main" else 9)
            op = maps(rows, trim, kind)
            assert all(op[3][x] == x for x in fixed)
            assert op[3][51] == 26 and op[3][26] == 20
            size = sizes_for(rows, cases[label])
            variants = [p for p in cases if p.startswith(f"joint_{trim}_{kind}_")]
            assert all(sizes_for(rows, cases[p]) == size for p in variants)
            bounds = scan(op, fixed, size, 3, 5)
            output.append(dict(policy=label, equivalent_component_policies=variants, fixed=fixed,
                               maps=[sorted(m.items()) for m in op], bounds=bounds))
            print(label, [(k, r["bound"], r["factors"], r["root"], r["orbit_witness_count"])
                          for k, r in bounds.items()], flush=True)
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, reference, Path(__file__), HERE / "TUPLE_PLAN.md",
                           HERE.parent / "quinary_trace_rank" / "selected.py")},
                  coordinates="zero-based header-inclusive raw output positions",
                  results=output, plant=plant())
    (HERE / "tuples.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    main()

