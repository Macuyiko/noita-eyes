import hashlib
import itertools
import json
import math
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def tail_counts(length, fixed, labels, limit):
    zero = (0,) * len(labels)
    index = {code: i for i, code in enumerate(labels)}
    last = index.get(fixed[-1], -1) if fixed else -1
    state = {(zero, last): 1}
    for _ in range(length):
        next_state = defaultdict(int)
        for (used, previous), ways in state.items():
            next_state[used, -1] += ways
            for i in range(len(labels)):
                if i == previous or used[i] == limit[i]:
                    continue
                changed = used[:i] + (used[i] + 1,) + used[i+1:]
                next_state[changed, i] += ways
        state = next_state
    counts = defaultdict(int)
    for (used, _), ways in state.items():
        counts[used] += ways
    return counts


def convolution(left, right, limit):
    result = defaultdict(int)
    for a, x in left.items():
        for b, y in right.items():
            total = tuple(i+j for i,j in zip(a,b))
            if all(x <= cap for x,cap in zip(total,limit)):
                result[total] += x*y
    return result


def exact(fixed, lengths, labels, limit):
    zero = (0,) * len(labels)
    numerator = denominator = {zero: 1}
    for prefix, length in zip(fixed, lengths, strict=True):
        counts = tail_counts(length, prefix, labels, limit)
        fixed_counts = [prefix.count(c) for c in labels]
        allowed = {k: v for k,v in counts.items() if all(a+b <= 1 for a,b in zip(k,fixed_counts))}
        numerator = convolution(numerator, allowed, limit)
        denominator = convolution(denominator, counts, limit)
    return numerator.get(limit, 0), denominator.get(limit, 0)


def combinatorial(fixed, lengths, label, limit):
    # After a fixed boundary copy the first tail slot is unavailable.
    paths = [n - int(bool(n and p and p[-1] == label)) for p,n in zip(fixed,lengths)]
    num = den = 0
    for counts in itertools.product(*(range(min(limit, (n+1)//2)+1) for n in paths)):
        if sum(counts) != limit:
            continue
        ways = math.prod(math.comb(n-c+1, c) for n,c in zip(paths, counts))
        den += ways
        if all(p.count(label)+c <= 1 for p,c in zip(fixed, counts)):
            num += ways
    return num, den


def brute_fixed(fixed, lengths, labels, totals):
    num = den = 0
    cuts = list(itertools.accumulate([0] + lengths))
    for assignments in itertools.product([-1, *labels], repeat=cuts[-1]):
        if tuple(assignments.count(c) for c in labels) != totals:
            continue
        rows = [p + list(assignments[i:j]) for p,i,j in zip(fixed,cuts,cuts[1:])]
        if any(x == y and x in labels for row in rows for x,y in zip(row,row[1:])):
            continue
        den += 1
        if all(row.count(c) <= 1 for row in rows for c in labels):
            num += 1
    return num, den


def preflight():
    rng = random.Random(924000)
    for _ in range(64):
        fixed = [rng.choice([[], [0], [27], [-1]]) for _ in range(3)]
        lengths = [rng.randrange(3) for _ in range(3)]
        for labels in [(0,), (27,), (0,27)]:
            limit = tuple(rng.randrange(4) for _ in labels)
            individual = exact(fixed,lengths,labels,limit)
            assert individual == brute_fixed(fixed,lengths,labels,limit)
            if len(labels) == 1:
                assert individual == combinatorial(fixed,lengths,labels[0],limit[0])
    return 192


def opening_lengths(rows):
    result = [0] * len(rows)
    for i,j in itertools.combinations(range(len(rows)),2):
        body_a, body_b = rows[i][1:], rows[j][1:]
        count = next((t for t,(a,b) in enumerate(zip(body_a,body_b)) if a != b),
                     min(len(body_a),len(body_b)))
        result[i] = max(result[i], count)
        result[j] = max(result[j], count)
    return result


def stats(num, den):
    fraction = Fraction(num, den)
    return dict(favorable=num, total=den, exact=str(fraction), probability=float(fraction))


def main():
    result = HERE / "result.json"
    assert not result.exists()
    begin = time.perf_counter()
    corpus = ROOT / "data/corpus.json"
    raw = json.loads(corpus.read_bytes())
    names = raw["names"]
    rows = [raw["full"][n] for n in names]
    assert sum(map(len,rows)) == 1036
    pre = preflight()
    opening = opening_lengths(rows)
    report = []
    for start in [0,1]:
        fixed = [row[start:1+n] for row,n in zip(rows,opening)]
        tails = [len(row)-1-n for row,n in zip(rows,opening)]
        counts = Counter(c for row in rows for c in row[start:])
        per_panel_unique = sorted(c for c in counts if all(row[start:].count(c) <= 1 for row in rows))
        peer_codes = sorted(c for c in counts if counts[c] in [counts[0],counts[27]])
        references = {}
        for code in peer_codes:
            total = counts[code] - sum(p.count(code) for p in fixed)
            num, den = exact(fixed,tails,(code,),(total,))
            assert (num,den) == combinatorial(fixed,tails,code,total)
            references[code] = dict(count=counts[code], tail_count=total, **stats(num,den))
            assert time.perf_counter() - begin < 60
        limits = tuple(counts[c]-sum(p.count(c) for p in fixed) for c in [0,27])
        joint = stats(*exact(fixed,tails,(0,27),limits))
        assert time.perf_counter() - begin < 60
        positions = {code:[[name,t,len(row)-1-t] for name,row in zip(names,rows)
                           for t in range(start,len(row)) if row[t] == code] for code in peer_codes}
        report.append(dict(start_raw=start, cells=sum(counts.values()), at_most_once_labels=per_panel_unique,
                           references=references, joint=joint, positions=positions,
                           terminal_symbols=[row[-1] for row in rows]))
        print(start, per_panel_unique, {k: round(v["probability"],5) for k,v in references.items()},
              round(joint["probability"],5), flush=True)
    paths = [corpus,HERE/"run.py",HERE/"PLAN.md"]
    result.write_text(json.dumps(dict(shared_body_openings=opening, preflight=pre, views=report,
        raw_coordinates="zero-based header-inclusive; third position field is distance to final cell",
        hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))


if __name__ == "__main__":
    main()
