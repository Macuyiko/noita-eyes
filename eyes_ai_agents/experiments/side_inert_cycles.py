"""Check whether enough paired East/West labels can travel on an untouched cycle."""
from pathlib import Path
import hashlib
import json
import random

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

ROOT = Path(__file__).resolve().parents[1]


def compatibility(east, west, n, m):
    mask = (1 << m) - 1
    def times(rows):
        bits = [0] * n
        for row in rows:
            for t, c in enumerate(row):
                bits[c] |= 1 << (t % m)
        return bits
    e, w = times(east), times(west)
    def allowed(bits):
        return not bits & (((bits << 1) & mask) | (bits >> (m - 1)))
    return [[allowed(x | y) for y in w] for x in e]


def bounds(matrix, m):
    n = len(matrix)
    matched = maximum_bipartite_matching(csr_matrix(matrix), perm_type='column')
    free = int(sum(matched >= 0))
    common = sum(matrix[i][i] for i in range(n))
    # Each transposition changes at most two diagonal entries.
    five = min(free, common + 10)
    if five >= m:
        from guard_crosslag_cover import minimize
        optimum, pairs = minimize([[int(not v) for v in row] for row in matrix], 5)
        five = n - optimum
    return dict(free=free, common=common, fiveUpper=five)


def plant():
    rng = random.Random(1487)
    for m in range(2,18):
        n = m + 8
        roots = [list(range(n))]
        rng.shuffle(roots[0])
        roots.append(roots[0].copy())
        for a,b in zip(range(0,min(10,n),2), range(1,min(10,n),2)):
            roots[1][a],roots[1][b]=roots[1][b],roots[1][a]
        groups = [[],[]]
        for side in range(2):
            for _ in range(4):
                deck=roots[side].copy()
                row=[]
                for _ in range(90):
                    h=rng.choice(list(range(0,m-1,2))+[m,m+2,m+4])
                    row.append(deck[h])
                    if h==m+2:
                        deck[m],deck[m+2]=deck[m+2],deck[m]
                    deck=deck[1:m]+deck[:1]+deck[m+1:]+deck[m:m+1]
                groups[side].append(row)
        matrix=compatibility(*groups,n,m)
        assert all(matrix[roots[0][j]][roots[1][j]] for j in range(m))
        assert bounds(matrix,m)['fiveUpper']>=m


if __name__ == '__main__':
    plant()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_bytes())['full']
    result={}
    for start in (0,1):
        sides=[[r[start:] for name,r in rows.items() if name.startswith(side)] for side in 'EW']
        results={m:bounds(compatibility(*sides,83,m),m) for m in range(1,84)}
        result[start]=results
        for tag in ('free','fiveUpper'):
            print(start,tag,[m for m,r in results.items() if r[tag]>=m])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(bounds=result, coordinates='raw0 or raw1 reset, full nine panels',plantSeed=1487,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,Path(__file__),Path(__file__).with_name('guard_crosslag_cover.py'))})))
