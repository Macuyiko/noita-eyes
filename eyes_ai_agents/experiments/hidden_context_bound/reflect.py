import itertools
import json
import random
from collections import defaultdict
from pathlib import Path

from counter import PATH_CAP, hitting, pack
from run import HERE, SOURCE, WINDOWS, digest


def extend(orientation, coefficients, move, parity):
    # Each new map composes on the left of the path already traversed.
    j = abs(move) - 1
    direction = -1 if parity[j] else 1
    update = 1 if move > 0 else -direction
    values = [direction * a for a in coefficients]
    values[j] += update
    return orientation ^ parity[j], values


def paths(maps, duplicated, parity):
    adjacent = defaultdict(set)
    for j, edges in enumerate(maps, 1):
        for x, y in edges:
            if x in duplicated or y in duplicated:
                continue
            adjacent[x].add((y, j))
            adjacent[y].add((x, -j))
    found = {}
    seen = 0

    def visit(nodes, moves, mask, orientation, coefficients):
        nonlocal seen
        if seen >= PATH_CAP:
            return
        seen += 1
        if moves and nodes[0] < nodes[-1] and not orientation and not any(coefficients):
            found.setdefault(mask, (nodes, moves))
            return
        if len(moves) == 8:
            return
        for y, move in sorted(adjacent[nodes[-1]]):
            flip, vector = extend(orientation, coefficients, move, parity)
            if y == nodes[0]:
                if flip:
                    found.setdefault(mask, (nodes + [y], moves + [move]))
            elif not (mask >> y & 1):
                visit(nodes + [y], moves + [move], mask | 1 << y, flip, vector)

    for x in sorted(adjacent):
        visit([x], [], 1 << x, 0, [0] * len(maps))
    return found, seen


def literal_replay(maps, duplicates, parity, chosen):
    used = set(duplicates)
    for nodes, moves in chosen:
        assert not used.intersection(nodes)
        used.update(nodes)
        assert len(nodes) == len(moves) + 1
        for x, y, move in zip(nodes, nodes[1:], moves):
            assert ((x, y) if move > 0 else (y, x)) in maps[abs(move) - 1]
        # Orientation is checked exactly, and independently enumerate basis
        # rotations modulo 29, large enough to avoid wrap for a path of 8.
        flips = sum(parity[abs(move) - 1] for move in moves) % 2
        if nodes[0] == nodes[-1]:
            assert flips == 1
        else:
            assert flips == 0
            for active, modulo in itertools.product(range(len(maps)), (11, 29)):
                positions = list(range(modulo))
                for move in moves:
                    i = abs(move) - 1
                    s = -1 if parity[i] else 1
                    k = int(i == active)
                    positions = [(s * x + (k if move > 0 else -s * k)) % modulo
                                 for x in positions]
                assert positions == list(range(modulo))


def control():
    rng = random.Random(58501)
    labels = list(range(83)) + list(range(13))
    rng.shuffle(labels)
    shifts = rng.sample(range(48), 4)
    parity = (1, 0, 1, 0)
    maps = []
    for sign, shift, width in zip(parity, shifts, (32, 33, 34, 17)):
        edges = set()
        for i in rng.sample(range(96), width):
            x, b = divmod(i, 2)
            y = (shift + (-x if sign else x)) % 48
            edges.add((labels[i], labels[2*y + (b ^ sign)]))
        maps.append(edges)
    candidates, count = paths(maps, set(range(13)), parity)
    assert not candidates
    return dict(parity=parity, shifts=shifts, partial_paths=count)


def main():
    prior = HERE / "result.json"
    earlier = json.loads(prior.read_bytes())
    assert earlier["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = [set(zip(rows[a][s:s+n], rows[b][t:t+n], strict=True))
            for a, s, b, t, n in WINDOWS]
    outcomes = {}
    for trim in (0, 1):
        source = next(r for r in earlier["results"] if r["cases"] == [f"windows_{trim}"])
        dup = {int(x) for x in source["by_eye"]} | ({81} if trim == 0 else set())
        by_sign = {}
        for parity in itertools.product((0, 1), repeat=4):
            found, visited = paths(maps, dup, parity)
            chosen, pack_steps = pack(found)
            literal_replay(maps, dup, parity, chosen)
            for certificate in found.values():
                literal_replay(maps, dup, parity, [certificate])
            hit = hitting(found)
            extra = len(hit["cover"]) if hit["complete"] else len(chosen)
            by_sign["".join(map(str, parity))] = dict(
                supports=len(found), visited=visited, packing=chosen, pack_steps=pack_steps,
                hitting=hit, certificates=list(found.values()), lower_bound=83 + len(dup) + extra)
        outcomes[trim] = dict(duplicated=sorted(dup), signs=by_sign,
                              minimum=min(row["lower_bound"] for row in by_sign.values()))
        print(trim, {p: r["lower_bound"] for p, r in by_sign.items()})
    result = dict(hashes={p.name: digest(p) for p in
                   (SOURCE, prior, Path(__file__), HERE / "counter.py", HERE / "REFLECT_PLAN.md")},
                   windows=WINDOWS, coordinates="zero-based header-inclusive starts plus length",
                   control=control(), results=outcomes)
    (HERE / "reflect.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

