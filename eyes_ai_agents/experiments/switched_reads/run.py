from collections import Counter
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAP = 100_000


def covers(edges):
    best = None
    answers = set()
    nodes = 0

    def visit(chosen, remaining):
        nonlocal best, nodes
        nodes += 1
        if nodes > CAP:
            raise OverflowError
        if not remaining:
            size = len(chosen)
            if best is None or size < best:
                best = size
                answers.clear()
            if size == best:
                answers.add(tuple(sorted(chosen)))
        elif best is None or len(chosen) < best:
            for vertex in remaining[0]:
                visit(chosen + [vertex], [edge for edge in remaining if vertex not in edge])

    try:
        visit([], edges)
    except OverflowError:
        return None, [], nodes
    return best, sorted(answers), nodes


def matching(pairs):
    weights = Counter(pairs)
    remaining = set(weights)
    total = 0
    nodes = 0
    while remaining:
        x, y = next(iter(remaining))
        left, right = {x}, {y}
        while True:
            new_left = left | {a for a, b in remaining if b in right}
            new_right = right | {b for a, b in remaining if a in left}
            if (new_left, new_right) == (left, right):
                break
            left, right = new_left, new_right
        component = {(a, b) for a, b in remaining if a in left}
        remaining -= component
        left = sorted(left)
        right = sorted(right)
        options = [[(j, weights[a, b]) for j, b in enumerate(right) if (a, b) in component] for a in left]

        @lru_cache(None)
        def solve(i, used):
            nonlocal nodes
            nodes += 1
            if nodes > CAP:
                raise OverflowError
            if i == len(left):
                return 0
            return max([solve(i + 1, used)] + [
                w + solve(i + 1, used | (1 << j)) for j, w in options[i] if not (used >> j) & 1
            ])

        try:
            total += solve(0, 0)
        except OverflowError:
            return None
    return len(pairs) - total


def conflicts(pairs):
    return [(i, j) for i, j in itertools.combinations(range(len(pairs)), 2)
            if (pairs[i][0] == pairs[j][0]) != (pairs[i][1] == pairs[j][1])]


def runs(rows, groups):
    classes = {(name, t + 1): i for i, group in enumerate(groups) for name, t in group}
    names = list(rows)
    for i, a in enumerate(names):
        for b in names[i:]:
            for delta in range(1 if a == b else 2 - len(rows[a]), len(rows[b]) - 1):
                start = max(1, 1 - delta)
                end = min(len(rows[a]), len(rows[b]) - delta)
                t = start
                while t < end:
                    if (a, t) not in classes or classes[a, t] != classes.get((b, t + delta)):
                        t += 1
                        continue
                    lo = t
                    while t < end and (a, t) in classes and classes[a, t] == classes.get((b, t + delta)):
                        t += 1
                    yield a, b, lo, t, delta


def analyze(rows, groups):
    bad = []
    count = 0
    for a, b, lo, hi, delta in runs(rows, groups):
        count += 1
        pairs = [(rows[a][t], rows[b][t + delta]) for t in range(lo, hi)]
        edges = conflicts(pairs)
        if edges:
            minimum, options, nodes = covers(edges)
            oracle = matching(pairs)
            assert minimum is None or oracle is None or minimum == oracle
            bad.append(dict(left=[a, lo, hi], right=[b, lo + delta, hi + delta],
                            pairs=pairs, conflicts=edges, minimum=minimum,
                            covers=[[lo + i for i in option] for option in options],
                            oracle=oracle, nodes=nodes))
    return dict(run_count=count, conflicts=bad)


def main():
    corpus_path = ROOT / 'data/corpus.json'
    source_path = ROOT / 'experiments/xgak_policy_closure/result.json'
    corpus = json.loads(corpus_path.read_bytes())
    prior = json.loads(source_path.read_bytes())
    rows = {n: corpus['full'][n] for n in corpus['names']}
    assert sum(map(len, rows.values())) == 1036
    rng = random.Random(385001)
    # Four distinct cards, gate reads slot zero, two readable slots, both
    # permutations move either readable card outside the read set.
    decks = [[0, 1, 2, 3], [0, 2, 1, 3]]
    updates = [(2, 3, 0, 1), (3, 2, 1, 0)]
    emitted = [[], []]
    differing = set()
    for t in range(60):
        letter = rng.randrange(2)
        slots = [letter ^ (deck[0] & 1) for deck in decks]
        if slots[0] != slots[1]:
            differing.add(t)
        for i, (deck, slot) in enumerate(zip(decks, slots)):
            card = deck[slot + 2]
            assert (deck.index(card) - 2) ^ (deck[0] & 1) == letter
            emitted[i].append(card)
            decks[i] = [deck[j] for j in updates[letter]]
    planted = list(zip(*emitted))
    assert conflicts(planted)
    assert all(i in differing or j in differing for i, j in conflicts(planted))
    assert all(x != y for row in emitted for x, y in zip(row, row[1:]))
    assert covers(conflicts([(26, 54), (26, 73)]))[0] == 1
    rename = rng.sample(range(83), 83)
    renamed = {n: [rename[v] for v in row] for n, row in rows.items()}
    reports = {}
    for policy in prior['policies']:
        report = analyze(rows, policy['groups'])
        control = analyze(renamed, policy['groups'])
        signature = lambda r: [(x['left'], x['right'], x['conflicts'], x['minimum'], x['covers']) for x in r['conflicts']]
        assert report['run_count'] == control['run_count'] and signature(report) == signature(control)
        reports[policy['name']] = report
        print(policy['name'], report['run_count'],
              [(r['left'], r['right'], r['minimum'], len(r['covers'])) for r in report['conflicts']])
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in (corpus_path, source_path, HERE / 'PLAN.md', HERE / 'run.py')}
    (HERE / 'result.json').write_text(json.dumps(dict(policies=reports, hashes=hashes, planted_pairs=planted,
                                                    differing=sorted(differing)), indent=2) + '\n')


if __name__ == '__main__':
    main()
