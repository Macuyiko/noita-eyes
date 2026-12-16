from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import load_corpus


def trails(row, cap=2_000_000):
    adj = defaultdict(Counter)
    for a, b in zip(row, row[1:]):
        adj[a][b] += 1
    path = [row[0]]
    nodes = 0

    def walk():
        nonlocal nodes
        nodes += 1
        if nodes > cap:
            raise RuntimeError("Unfinished enumeration")
        if len(path) == len(row):
            assert path[-1] == row[-1]
            yield tuple(path)
            return
        for y in adj[path[-1]]:
            edges = adj[path[-1]]
            if edges[y]:
                edges[y] -= 1
                path.append(y)
                yield from walk()
                path.pop()
                edges[y] += 1

    yield from walk()


def fours(row):
    return Counter(tuple(row[i:i+4]) for i in range(len(row)-3))


def repeat_count(row, i, j, length):
    forward, backward = {}, {}
    for k in range(length):
        a, b = row[i+k], row[j+k]
        if a == b or forward.setdefault(a,b) != b or backward.setdefault(b,a) != a:
            return k-len(set(row[i:i+k])), k
    return length-len(forward), length


def scan(row):
    return max(repeat_count(row,i,j,min(j-i,len(row)-j))
               for j in range(62,len(row)) for i in range(j))


def run():
    assert set(trails([0,1,0,2,0])) == {(0,1,0,2,0),(0,2,0,1,0)}
    c = load_corpus()
    row = c['E2']
    prefix = tuple(row[:61])
    fixed_four = sum((fours(r) for n,r in c.items() if n!='E2'),Counter())
    common_four = {k:v for k,v in (fixed_four+fours(row)).items() if v>1}
    target = repeat_count(row,39,74,32)
    overall = scan(row)
    counts_all = Counter()
    counts_strict = Counter()
    variations = 0
    total = 0
    for trail in trails(row[61:]):
        r = prefix+trail
        assert r[:62] == tuple(row[:62])
        assert Counter(zip(r,r[1:])) == Counter(zip(row,row[1:]))
        counts_all[repeat_count(r,39,74,32)] += 1
        total += 1
        four = fixed_four+fours(r)
        if {k:v for k,v in four.items() if v>1} == common_four:
            counts_strict[repeat_count(r,39,74,32)] += 1
            variations += r[74:106]!=tuple(row[74:106])
    n, at_least_joint, at_least_repeat = map(int,(HERE/"scan.out").read_text().split())
    assert n == total
    result = dict(at_least_joint=at_least_joint, at_least_repeat=at_least_repeat, total=total, strict=sum(counts_strict.values()), variations=variations,
                  target=target, scan=overall, hist=[(a,b,n) for (a,b),n in sorted(counts_all.items())],
                  strict_hist=[(key,n) for key,n in sorted(counts_strict.items())],
                  coordinates="zero-based header-inclusive half-open",
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                          [ROOT/'data/corpus.json',Path(__file__),HERE/'audit.py',HERE/'scan.cpp',HERE/'scan.out',HERE/'e2.in']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2))
    print(total, result['strict'], variations, target, overall,
          sum(v for key,v in counts_strict.items() if key>=target),
          at_least_joint, at_least_repeat)


if __name__ == '__main__':
    run()

