import itertools
import json
import random
from collections import defaultdict
from pathlib import Path

from run import HERE, SOURCE, WINDOWS, digest


def inverse(word):
    return [-x for x in reversed(word)]


def relations(maps, duplicated):
    graph = defaultdict(list)
    for j, edges in enumerate(maps, 1):
        for x, y in sorted(edges):
            if x in duplicated or y in duplicated:
                continue
            graph[x].append((y, j))
            graph[y].append((x, -j))
    paths = {}
    sizes = []
    for root in sorted(graph):
        if root in paths:
            continue
        paths[root] = []
        todo = [root]
        size = 0
        while todo:
            x = todo.pop()
            size += 1
            for y, move in graph[x]:
                if y not in paths:
                    paths[y] = paths[x] + [move]
                    todo.append(y)
        sizes.append(size)
    rels = set()
    for x, outgoing in graph.items():
        for y, g in outgoing:
            raw = paths[x] + [g] + inverse(paths[y])
            reduced = []
            for move in raw:
                if reduced and reduced[-1] == -move:
                    reduced.pop()
                else:
                    reduced.append(move)
            if reduced:
                rels.add(min(tuple(reduced), tuple(inverse(reduced))))
    return sorted(rels), sorted(sizes, reverse=True)


def basis(size, words, p):
    pivots = {}
    for word in words:
        row = [0] * size
        for move in word:
            row[abs(move) - 1] += 1 if move > 0 else -1
        row = [x % p for x in row]
        for i in range(size):
            if row[i] == 0:
                continue
            if i not in pivots:
                scale = pow(row[i], -1, p)
                pivots[i] = [(x * scale) % p for x in row]
                break
            scale = row[i]
            row = [(x - scale * y) % p for x, y in zip(row, pivots[i])]
    return pivots


def abelianization_order(size, words):
    matrix = []
    for word in words:
        row = [0] * size
        for move in word:
            row[abs(move) - 1] += 1 if move > 0 else -1
        matrix.append(row)
    order = 1
    for col in range(size):
        pivot = next((i for i in range(col, len(matrix)) if matrix[i][col]), None)
        if pivot is None:
            return None
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        for j in range(col + 1, len(matrix)):
            while matrix[j][col]:
                multiple = matrix[col][col] // matrix[j][col]
                remainder = [a - multiple * b for a, b in zip(matrix[col], matrix[j])]
                matrix[col], matrix[j] = matrix[j], remainder
        order *= abs(matrix[col][col])
    for prime in (2, 3, 5, 7):
        assert (order % prime == 0) == (len(basis(size, words, prime)) < size)
    return order

def homs(size, words, p):
    pivots = basis(size, words, p)
    free = sorted(set(range(size)) - pivots.keys())
    result = []
    for values in itertools.product(range(p), repeat=len(free)):
        if not any(values):
            continue
        row = [0] * size
        for i, value in zip(free, values):
            row[i] = value
        for i in sorted(pivots, reverse=True):
            row[i] = -sum(x * y for x, y in zip(row, pivots[i])) % p
        assert all(sum(row[abs(m) - 1] * (1 if m > 0 else -1) for m in word) % p == 0
                   for word in words)
        if next(x for x in row if x) == 1:
            result.append(row)
    return result


def kernel(size, words, p, quotient):
    # Lift the presentation to its p cosets and contract a spanning tree.
    tree = set()
    seen = {0}
    while len(seen) < p:
        for c, i in itertools.product(sorted(seen), range(size)):
            nxt = (c + quotient[i]) % p
            if nxt not in seen:
                tree.add((c, i))
                seen.add(nxt)
                break
    names = {edge: i for i, edge in enumerate(
        (e for e in itertools.product(range(p), range(size)) if e not in tree), 1)}
    lifted = []
    for c, word in itertools.product(range(p), words):
        state = c
        sequence = []
        for move in word:
            j = abs(move) - 1
            if move > 0:
                edge = state, j
                state = (state + quotient[j]) % p
            else:
                state = (state - quotient[j]) % p
                edge = state, j
            if edge in names:
                sequence.append(names[edge] * (1 if move > 0 else -1))
        assert state == c
        if sequence:
            lifted.append(sequence)
    return len(names), lifted


def check():
    assert abelianization_order(1, [[1, 1, 1, 1]]) == 4
    size, words = kernel(1, [[1, 1, 1, 1]], 2, [1])
    assert homs(size, words, 2) == [[1]] and not homs(size, words, 3)
    rels = [[1, 1], [2, 2, 2], [1, 2, 1, 2]]
    assert abelianization_order(2, rels) == 2
    size, words = kernel(2, rels, 2, [1, 0])
    assert abelianization_order(size, words) == 3
    assert not homs(size, words, 2) and len(homs(size, words, 3)) == 1
    rng = random.Random(58603)
    labels = list(range(83)) + list(range(13))
    rng.shuffle(labels)
    moves = [(1, 7), (0, 3), (1, 11), (0, 2)]
    def step(state, move):
        b, x = state
        s, k = moves[abs(move) - 1]
        sign = -1 if s else 1
        return b ^ s, (sign * x + (k if move > 0 else -sign * k)) % 48

    planted = []
    for i, width in enumerate((32, 33, 34, 17), 1):
        m = set()
        for x in rng.sample(range(96), width):
            b, k = step(divmod(x, 48), i)
            m.add((labels[x], labels[48*b + k]))
        planted.append(m)
    words, sizes = relations(planted, set(range(13)))
    for word in words:
        state = (0, 0)
        for move in word:
            state = step(state, move)
        assert state == (0, 0)
    return dict(moves=moves, relation_count=len(words), sizes=sizes)


def main():
    baseline = HERE / "result.json"
    earlier = json.loads(baseline.read_bytes())
    assert earlier["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = [set(zip(rows[a][i:i+n], rows[b][j:j+n], strict=True))
            for a, i, b, j, n in WINDOWS]
    results = {}
    for trim in (0, 1):
        record = next(r for r in earlier["results"] if r["cases"] == [f"windows_{trim}"])
        duplicates = {int(x) for x in record["by_eye"]} | ({81} if trim == 0 else set())
        words, sizes = relations(maps, duplicates)
        quotients = []
        for p in (2, 3):
            for q in homs(4, words, p):
                n, lifted = kernel(4, words, p, q)
                quotients.append(dict(prime=p, quotient=q, generators=n,
                                      lifted=lifted, abelianization_order=abelianization_order(n, lifted), ranks={r:len(basis(n, lifted, r)) for r in (2, 3)}))
        results[trim] = dict(duplicated=sorted(duplicates), relations=words, components=sizes,
                             abelianization_order=abelianization_order(4, words),
                             ranks={p:len(basis(4, words, p)) for p in (2, 3)}, quotients=quotients)
        print(trim, sizes, results[trim]["ranks"],
              results[trim]["abelianization_order"],
              [(q["prime"], q["quotient"], q["abelianization_order"]) for q in quotients])
    receipt = dict(hashes={p.name: digest(p) for p in (SOURCE, baseline, Path(__file__),
                                                        HERE / "GROUP_PLAN.md", HERE / "run.py")},
                   coordinates="zero-based header-inclusive starts and lengths",
                   windows=WINDOWS, controls=check(), results=results)
    (HERE / "group.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

