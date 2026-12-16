"""Exploit the affine multiplier homomorphism on observed ordered-pair paths."""

import json
from collections import defaultdict, deque
from itertools import permutations
from pathlib import Path

from run import CORPUS, HERE, actual_groups, controls, sha


def tags(names, windows):
    primitive = {}
    for _, copies in windows.items():
        for target in copies[1:]:
            primitive[f"{copies[0]}-{target}"] = len(primitive)
    for name in ("stutter", "pre"):
        if name in names:
            primitive[name] = len(primitive)
    count = len(primitive)
    output = {}
    for name in names:
        v = [0]*count
        if name in primitive:
            v[primitive[name]] = 1
        else:
            a, b = name.split("-")
            base = next(r[0] for r in windows.values() if a in r)
            v[primitive[f"{base}-{a}"]] = -1
            v[primitive[f"{base}-{b}"]] = 1
        output[name] = tuple(v)
    return output


def op(a, b, sign):
    return tuple(x+sign*y for x, y in zip(a, b, strict=True))


def graph(maps, direction):
    adj = defaultdict(list)
    for name, f in maps.items():
        weight = direction[name]
        neg = tuple(-v for v in weight)
        for a, b in permutations(sorted(f), 2):
            x, y = (a, b), (f[a], f[b])
            adj[x].append((y, weight, [name, 1]))
            adj[y].append((x, neg, [name, -1]))
    return adj


def traversal(adj, width):
    forest = {}
    equations = {}
    queries = {}
    zero = (0,)*width
    for vertex in sorted(adj):
        if vertex in forest:
            continue
        forest[vertex] = (zero, [])
        pending = deque([vertex])
        by_first = defaultdict(list)
        while pending:
            x = pending.popleft()
            weight, path = forest[x]
            by_first[x[0]].append(x)
            for y, net, step in adj[x]:
                following = op(weight, net, 1)
                if y not in forest:
                    forest[y] = (following, path+[step])
                    pending.append(y)
                    continue
                discrepancy = op(following, forest[y][0], -1)
                if any(discrepancy):
                    equations.setdefault(discrepancy, (vertex, path+[step]+inverse(forest[y][1]), vertex))
        for points in by_first.values():
            for x, y in permutations(points, 2):
                xw, xp = forest[x]
                yw, yp = forest[y]
                v = op(yw, xw, -1)
                queries.setdefault(v, (x, inverse(xp)+yp, y))
    return equations, queries


def inverse(path):
    return [[a, -sign] for a, sign in reversed(path)]


def reduce_row(row, basis, prime):
    residue = [v % prime for v in row]
    combo = {}
    for pivot, (right, terms) in sorted(basis.items()):
        scale = residue[pivot]
        if scale:
            residue = [(a-scale*b) % prime for a, b in zip(residue, right, strict=True)]
            for i, value in terms.items():
                combo[i] = (combo.get(i, 0)+scale*value) % prime
    return residue, combo


def rref(rows, prime):
    basis = {}
    for k, row in enumerate(rows):
        rest, used = reduce_row(row, basis, prime)
        if not any(rest):
            continue
        at = next(i for i, x in enumerate(rest) if x)
        scale = pow(rest[at], -1, prime)
        terms = {i: (-a*scale) % prime for i, a in used.items()}
        terms[k] = scale
        basis[at] = ([v*scale % prime for v in rest], terms)
    return basis


def proof(groups, tagger):
    output, maps = {}, {}
    for stage, added in groups.items():
        maps.update(added)
        direction = tagger(maps)
        adj = graph(maps, direction)
        equations, queries = traversal(adj, len(next(iter(direction.values()))))
        rows = list(equations)
        primes = (2, 41)
        bases = [rref(rows, p) for p in primes]
        forced = []
        for row, path in queries.items():
            reduced = [reduce_row(row, base, p) for base, p in zip(bases, primes, strict=True)]
            if all(not any(rem) for rem, _ in reduced):
                evidence = {p: [[c, rows[i], equations[rows[i]]] for i, c in sorted(used.items()) if c]
                            for p, (_, used) in zip(primes, reduced, strict=True)}
                forced.append(dict(lift=row, probe=path, linear=evidence))
        output[stage] = dict(ordered_pairs=len(adj), multiplier_variables=len(next(iter(direction.values()))),
                             loop_vectors=len(rows), query_vectors=len(queries),
                             ranks=[len(b) for b in bases], direction=direction,
                             witness=forced[0] if forced else None, forced_vectors=len(forced))
        print(stage, len(adj), len(rows), len(queries), [len(b) for b in bases], len(forced), flush=True)
    return output


def calibrated_groups():
    source = controls(2)["true"]
    first = {a: a+13 for a in range(1, 13)}
    # A strongly determined perturbation with a fixed point and a move.
    second = first.copy()
    second[4], second[5] = second[5], second[4]
    return dict(true=dict(source, T=first), corrupt={"Q": second})


def calibration_tags(maps):
    return {name: tuple(int(k == j) for k in range(len(maps))) for j, name in enumerate(maps)}


def main():
    rows = json.loads(CORPUS.read_bytes())["full"]
    base = {"early": ("W134", "W164", "E239", "E274"), "late": ("E468", "W471", "E569")}
    target = proof(actual_groups(rows, 2), lambda maps: tags(maps, base))
    calibration = proof(calibrated_groups(), calibration_tags)
    assert not calibration["true"]["witness"] and calibration["corrupt"]["witness"]
    result = dict(target=target, control=calibration,
                  hashes={p.name: sha(p) for p in (Path(__file__), CORPUS, HERE/"run.py", HERE/"PLAN.md")})
    (HERE/"multipliers.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
