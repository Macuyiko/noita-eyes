"""Find one literal affine chart for the early four-copy and stutter constraints."""

import json
import random
from collections import defaultdict, deque
from pathlib import Path

from run import CORPUS, HERE, P, actual_groups, sha


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True)) % P


def components(maps, slopes):
    adj = defaultdict(list)
    n = len(maps)
    for k, ((_, f), a) in enumerate(zip(maps.items(), slopes, strict=True)):
        ai = pow(a, -1, P)
        for x, y in f.items():
            adj[x].append((y, a, k, 1))
            adj[y].append((x, ai, k, -ai))
    values = {}
    output = []
    for start in sorted(adj):
        if start in values:
            continue
        values[start] = [1]+[0]*n
        todo = deque([start])
        vertices = []
        conditions = set()
        while todo:
            x = todo.popleft()
            vertices.append(x)
            for y, a, k, b in adj[x]:
                image = [v*a % P for v in values[x]]
                image[k+1] = (image[k+1]+b) % P
                if y not in values:
                    values[y] = image
                    todo.append(y)
                else:
                    eq = tuple((u-v) % P for u, v in zip(values[y], image, strict=True))
                    if any(eq):
                        conditions.add(eq)
        output.append(([(x, values[x]) for x in vertices], sorted(conditions)))
    return sorted(output, key=lambda item: -len(item[0]))


def candidates(parts, slopes):
    equations = []
    seed_rules = [[0]*len(slopes)]
    equations.extend(v[1:] for v in parts[0][1])
    for _, conditions in parts[1:]:
        pivot = next((v for v in conditions if v[0]), None)
        rule = [(-c*pow(pivot[0], -1, P)) % P for c in pivot[1:]] if pivot else None
        seed_rules.append(rule)
        for row in conditions:
            equations.append([(a+row[0]*b) % P for a, b in zip(row[1:], rule, strict=True)]
                             if rule else list(row[1:]))
    basis = {}
    for row in equations:
        for j in sorted(basis):
            row = [(a-row[j]*b) % P for a, b in zip(row, basis[j], strict=True)]
        if any(row):
            pivot = next(i for i, c in enumerate(row) if c)
            scale = pow(row[pivot], -1, P)
            basis[pivot] = [(c*scale) % P for c in row]
    return seed_rules, basis


def materialize(parts, seed_rules, intercept):
    choices = []
    for (labels, _), force in zip(parts, seed_rules, strict=True):
        seeds = range(P) if force is None else [dot(force, intercept)]
        expressions = [(x, coeff[0], dot(coeff[1:], intercept)) for x, coeff in labels]
        placements = []
        for val in seeds:
            chart = {x: (a*val+b) % P for x, a, b in expressions}
            used = set(chart.values())
            if len(used) == len(chart):
                placements.append((sum(1 << a for a in used), chart))
        choices.append(placements)
    remaining = sorted(choices, key=len)
    attempts = 0

    def pack(i, occupied):
        nonlocal attempts
        if i == len(remaining):
            return {}
        for mask, subset in remaining[i]:
            if occupied & mask:
                continue
            if attempts >= 200:
                break
            attempts += 1
            rest = pack(i+1, occupied | mask)
            if rest is not None:
                return rest | subset
        return None

    return pack(0, 0)


def main():
    raw = json.loads(CORPUS.read_bytes())["full"]
    family = actual_groups(raw, 2)
    basis_maps = {name: mapping for name, mapping in family["early"].items() if name.startswith("W134-")}
    basis_maps.update(family["stutter"])
    rng = random.Random(114900)
    result = None
    for i in range(256):
        a = [rng.randrange(1, P) for _ in basis_maps]
        parts = components(basis_maps, a)
        seed_rules, basis = candidates(parts, a)
        for j in range(48):
            b = [rng.randrange(P) for _ in basis_maps]
            for col in sorted(basis, reverse=True):
                b[col] = -dot(basis[col][col+1:], b[col+1:]) % P
            chart = materialize(parts, seed_rules, b)
            if chart is not None:
                other = iter(sorted(set(range(P))-set(chart.values())))
                q = [chart[x] if x in chart else next(other) for x in range(P)]
                assert len(set(q)) == P
                for (name, f), rate, shift in zip(basis_maps.items(), a, b, strict=True):
                    assert all((rate*q[x]+shift) % P == q[y] for x, y in f.items()), name
                result = dict(chart=q, chart_sha256=__import__("hashlib").sha256(bytes(q)).hexdigest(),
                              affine={name: [m, k] for name, m, k in zip(basis_maps, a, b, strict=True)},
                              attempts=[i+1, j+1], component_sizes=[len(r[0]) for r in parts])
                break
        if result:
            break
    payload = dict(witness=result, hashes={p.name: sha(p) for p in
                   (Path(__file__), CORPUS, HERE/"run.py", HERE/"WITNESS_PLAN.md")})
    (HERE/"physical.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(result, flush=True)


if __name__ == "__main__":
    main()
