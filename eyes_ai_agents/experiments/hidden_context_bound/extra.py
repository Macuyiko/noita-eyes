import itertools
import json
import math
import random
from collections import Counter
from pathlib import Path

from group import abelianization_order, homs, kernel, relations
from group_audit import index
from run import HERE, SOURCE, WINDOWS, digest

SMALL_PRIMES = (2, 3, 5, 7)


def analyze(maps, excluded):
    words, components = relations(maps, excluded)
    degree = max(components, default=1)
    order = abelianization_order(4, words)
    lifted = None
    cap = 1 if order == 1 else None
    if order in SMALL_PRIMES:
        [q] = homs(4, words, order)
        n, rels = kernel(4, words, order, q)
        k = abelianization_order(n, rels)
        if k == 1:
            cap = order
        lifted = (n, rels, k)
    return degree, order, cap, words, lifted


def excluded_at_order(degree, order, cap, total):
    if cap is not None and cap < degree:
        return True
    if order is None:
        return False
    # The generated subgroup is solvable. It is nontrivial when degree > 1,
    # and its nontrivial abelianization divides both the presentation's
    # abelianization and the ambient group order.
    return degree > 1 and math.gcd(order, total) == 1


def audit(maps, duplicate, degree, order, words, lifted):
    assert (index(4, words) or None) == order
    if lifted is not None:
        n, rels, k = lifted
        assert (index(n, rels) or None) == k
    directions = {}
    for j, m in enumerate(maps, 1):
        directions[j] = {x: y for x, y in m if x not in duplicate and y not in duplicate}
        directions[-j] = {y: x for x, y in directions[j].items()}

    def follows(x, w):
        for move in w:
            x = directions[move].get(x)
            if x is None:
                return False
        return True

    def closes(start, word):
        x = start
        for move in word:
            x = directions[move].get(x)
            if x is None:
                return False
        return x == start

    assert all(any(closes(x, w) for x in range(83)) for w in words)
    assert all(follows(x, ()) for x in range(83))
    unseen = set(range(83)) - duplicate
    sizes = []
    while unseen:
        stack = [unseen.pop()]
        size = 0
        while stack:
            x = stack.pop()
            size += 1
            for move in directions.values():
                y = move.get(x)
                if y in unseen:
                    unseen.remove(y)
                    stack.append(y)
        sizes.append(size)
    assert max(sizes, default=1) == degree


def sweep(maps, duplicate, initial, plant=False):
    eyes = sorted(set(range(83)) - duplicate)
    records = {}
    for k in range(3):
        arbitrary = 0
        finite = 0
        profiles = Counter()
        survivors = []
        finite_survivors = []
        for extra in itertools.combinations(eyes, k):
            removed = duplicate.union(extra)
            degree, order, cap, words, lifted = analyze(maps, removed)
            reject = cap is not None and cap < degree
            # Test every state budget from k through two; a model of total
            # size initial+budget can spend fewer than budget extra states.
            at_order = {total: excluded_at_order(degree, order, cap, total)
                        for total in range(initial + k, initial + 3)}
            if plant:
                assert not reject and not excluded_at_order(degree, order, cap, 96)
            arbitrary += reject
            finite += at_order[initial + k]
            profiles[(order, cap)] += 1
            if not reject:
                survivors.append(extra)
            for total, fail in at_order.items():
                if not fail:
                    finite_survivors.append((extra, total))
            if not plant and (not reject or k == 0):
                audit(maps, removed, degree, order, words, lifted)
        records[k] = dict(tested=math.comb(len(eyes), k), arbitrary_excluded=arbitrary,
                          finite_exact_budget_excluded=finite, profiles=[
                              [order, cap, count] for (order, cap), count in profiles.items()],
                          survivors=survivors, finite_survivors=finite_survivors)
    return records


def plant():
    rng = random.Random(587)
    labels = list(range(83)) + list(range(13))
    rng.shuffle(labels)
    moves = [(1, 17), (0, 9), (1, 21), (0, 2)]
    maps = []
    for (flip, shift), width in zip(moves, (32, 33, 34, 17), strict=True):
        m = set()
        for x in rng.sample(range(96), width):
            b, n = divmod(x, 48)
            y = ((b ^ flip) * 48) + (shift + (-n if flip else n)) % 48
            m.add((labels[x], labels[y]))
        maps.append(m)
    result = sweep(maps, set(range(13)), 96, plant=True)
    return dict(moves=moves, tested=sum(r["tested"] for r in result.values()))


def main():
    parent = HERE / "group.json"
    old = json.loads(parent.read_bytes())
    assert old["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = [set(zip(rows[a][i:i+n], rows[b][j:j+n], strict=True))
            for a, i, b, j, n in WINDOWS]
    results = {}
    for trim in (0, 1):
        duplicates = set(old["results"][str(trim)]["duplicated"])
        records = sweep(maps, duplicates, 83 + len(duplicates))
        results[trim] = dict(duplicated=sorted(duplicates), records=records)
        print(trim, [(k, r["tested"], r["arbitrary_excluded"], r["finite_exact_budget_excluded"])
                     for k, r in records.items()])
        print("finite survivors by ambient order",
              Counter(total for r in records.values() for _, total in r["finite_survivors"]))
    receipt = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, parent, Path(__file__), HERE / "group.py", HERE / "group_audit.py",
                   HERE / "EXTRA_PLAN.md")}, coordinates="zero-based header-inclusive starts and lengths",
                  windows=WINDOWS, controls=plant(), results=results)
    (HERE / "extra.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
