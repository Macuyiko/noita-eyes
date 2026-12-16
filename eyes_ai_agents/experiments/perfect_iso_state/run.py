import itertools
import json
import math
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, WINDOWS, digest
from selected import policies

CAP = 100000


def components(rows, ties):
    graph = {x: set() for x in range(83)}
    for group in ties:
        labels = {rows[p][i] for p, i in group}
        for x in labels:
            graph[x].update(labels-{x})
    result = {}
    for x in graph:
        if x in result:
            continue
        seen = {x}
        stack = [x]
        while stack:
            y = stack.pop()
            rest = graph[y]-seen
            seen.update(rest)
            stack.extend(rest)
        for y in seen:
            result[y] = sorted(seen)
    return result


def mappings(rows, trim):
    ops = {}
    for i, (a, s, b, t, length) in enumerate(WINDOWS, 1):
        edges = list(zip(rows[a][s+trim:s+length], rows[b][t+trim:t+length], strict=True))
        m = dict(edges)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x, y in edges)
        ops[i] = m
        ops[-i] = {y: x for x, y in m.items()}
    return ops


def order_certificate(m):
    # Open paths give a lower bound; closed components give divisors.
    inverse = {y: x for x, y in m.items()}
    open_paths = []
    closed = []
    touched = set()
    for x in sorted(m.keys()-inverse.keys()):
        path = [x]
        while path[-1] in m:
            path.append(m[path[-1]])
        touched.update(path)
        open_paths.append(path)
    for x in sorted(m.keys()-touched):
        if x in touched:
            continue
        path = [x]
        while m[path[-1]] != x:
            path.append(m[path[-1]])
        touched.update(path)
        closed.append(path)
    divisor = math.lcm(*(len(p) for p in closed))
    chain = max(open_paths, key=len, default=[])
    minimum = divisor*max(1, (len(chain)+divisor-1)//divisor)
    return dict(minimum=minimum, divisor=divisor, chain=chain,
                cycles=[p for p in closed if len(p) > 1])


def compose(ops):
    queue = deque([((), {i:i for i in range(83)})])
    seen = set()
    certificates = []
    capped = False
    while queue:
        word, map0 = queue.popleft()
        if word:
            fixed = [x for x, y in map0.items() if x == y]
            if fixed and any(x != y for x, y in map0.items()):
                certificates.append(dict(word=word, fixed=fixed, **order_certificate(map0)))
        if len(word) == 6:
            continue
        for j, op in ops.items():
            if word and j == -word[-1]:
                continue
            m = {x: op[y] for x, y in map0.items() if y in op}
            if len(m) < 2:
                continue
            key = tuple(sorted(m.items())), j
            if key in seen:
                continue
            if len(seen) == CAP:
                capped = True
                continue
            seen.add(key)
            queue.append((word+(j,), m))
    return certificates, len(seen), capped


def verify_word(ops, r):
    word = r["word"]

    def through(x):
        for j in word:
            x = ops[j][x]
        return x
    assert through(r["eye"]) == r["eye"]
    chain = r["chain"]
    assert len(chain) == len(set(chain))
    assert all(through(x) == y for x, y in zip(chain, chain[1:]))
    for p in r["cycles"]:
        assert len(p) == len(set(p))
        assert [through(x) for x in p] == p[1:]+p[:1]


def pair_maps(moves, outputs):
    n = len(outputs)
    pending = set(itertools.product(range(n), repeat=2))
    while pending:
        todo = [pending.pop()]
        f, g = {}, {}
        while todo:
            a, b = todo.pop()
            for x, y in zip(outputs[a], outputs[b], strict=True):
                if f.setdefault(x, y) != y or g.setdefault(y, x) != x:
                    return False
            for move in moves:
                pair = move[a], move[b]
                if pair in pending:
                    pending.remove(pair)
                    todo.append(pair)
    return True


def reachable(start, moves):
    found, stack = {start}, [start]
    while stack:
        x = stack.pop()
        for move in moves:
            y = move[x]
            if y not in found:
                found.add(y)
                stack.append(y)
    return found


def minimal(moves, outputs):
    tags = [0]*len(outputs)
    while True:
        by_signature = {}
        new = [by_signature.setdefault((outputs[x], tuple(tags[m[x]] for m in moves)),
                                       len(by_signature)) for x in range(len(outputs))]
        if new == tags:
            break
        tags = new
    n = max(tags)+1
    representatives = [tags.index(i) for i in range(n)]
    actions = [tuple(tags[m[x]] for x in representatives) for m in moves]
    assert all(len(set(a)) == n for a in actions)
    return actions, [outputs[x] for x in representatives]


def verify_regular(moves, outputs):
    moves, outputs = minimal(moves, outputs)
    n = len(outputs)
    for x in range(n):
        assert len(reachable(x, moves)) == n
    # Reachable synchronized images of one chosen state determine
    # unique images of every other state.
    for y in range(n):
        start = (0, y)
        found, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for m in moves:
                pair = m[x], m[y]
                if pair not in found:
                    found.add(pair)
                    todo.append(pair)
        assert len(found) == n
    support = [set(o) for o in zip(*outputs)]
    for a, b in itertools.combinations(support, 2):
        assert not (a & b) or a == b
    for i, orbit in enumerate(support):
        assert n % len(orbit) == 0
        assert all(Counter(o[i] for o in outputs)[x] == n // len(orbit) for x in orbit)
    return n


def controls():
    perms = list(itertools.permutations(range(3)))
    tested = passing = 0
    for moves in itertools.product(perms, repeat=2):
        if len(reachable(0, moves)) != 3:
            continue
        for raw in itertools.product(range(2), repeat=6):
            out = [raw[i:i+2] for i in range(0, 6, 2)]
            tested += 1
            if pair_maps(moves, out):
                passing += 1
                verify_regular(moves, out)
    def multiply(a, b):
        return tuple(a[i] for i in b)
    generators = [(1, 0, 2), (1, 2, 0)]
    moves = [tuple(perms.index(multiply(a, b)) for a in perms) for b in generators]
    out = [(a[0], a[1]) for a in perms]
    assert pair_maps(moves, out) and verify_regular(moves, out) == 6
    assert not pair_maps(generators, [(0, 0), (1, 1), (2, 2)])
    return dict(tiny_tested=tested, tiny_passing=passing, nonabelian_states=6,
                nonabelian_support=3, alias_multiplicity=2)


def main():
    validation = controls()
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    report = []
    cases = policies()
    for trim in (0, 1):
        ops = mappings(rows, trim)
        certificates, retained, capped = compose(ops)
        for name, ties in cases.items():
            if not (name == f"long_{trim}" or name.startswith(f"joint_{trim}_")):
                continue
            links = components(rows, ties)
            best = dict(bound=max(map(len, links.values())), eye=None)
            for candidate in certificates:
                eye = max(candidate["fixed"], key=lambda x: (len(links[x]), -x))
                size = len(links[eye])
                bound = size*candidate["minimum"]
                if bound > best["bound"]:
                    best = dict(bound=bound, eye=eye, orbit_lower=size,
                                component=links[eye], **candidate)
            if best["eye"] is not None:
                verify_word(ops, best)
            report.append(dict(policy=name, trim=trim, retained=retained, capped=capped, **best))
            print(name, best["bound"], best.get("orbit_lower"), best.get("minimum"),
                  best.get("word"), best.get("eye"))
    result = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "PLAN.md",
                           HERE.parent / "quinary_trace_rank" / "selected.py")},
                  coordinates="zero-based header-inclusive starts plus lengths",
                  windows=WINDOWS, controls=validation, results=report)
    (HERE / "result.json").write_text(json.dumps(result, separators=(",", ":"))+"\n",
                                      encoding="utf-8")


if __name__ == "__main__":
    main()
