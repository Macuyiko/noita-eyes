"""Single West mismatch: homogeneous modular equations, including both phase jumps."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import numpy as np


def equations(pairs, east_ties, skip, stride, n):
    # Three free intercept terms: initial offset, insertion jump, mismatch jump.
    rows = []
    for i, (w, e, post) in enumerate(pairs):
        if i == skip:
            continue
        row = np.zeros(n + 3, dtype=int)
        row[e] += 1
        row[w] -= stride
        row[n:] = [-1, -post, -int(i > skip)]
        rows.append(row)
    for a,b,c,d in east_ties:
        row = np.zeros(n + 3, dtype=int)
        for label,sign in [(a,1),(b,-1),(c,-1),(d,1)]:
            row[label] += sign
        rows.append(row)
    return np.array(rows) % n


def basis(matrix, n):
    a = matrix.copy()
    rank = 0
    pivots = []
    for j in range(a.shape[1]):
        hits = np.flatnonzero(a[rank:, j])
        if not hits.size:
            continue
        k = rank + hits[0]
        a[[rank,k]] = a[[k,rank]]
        row = (a[rank] * pow(int(a[rank,j]), -1, n)) % n
        indices = np.flatnonzero(a[:,j])
        a[indices] = (a[indices] - a[indices,j,None] * row) % n
        a[rank] = row
        pivots.append(j)
        rank += 1
    free = sorted(set(range(a.shape[1])) - set(pivots))
    result = np.zeros((a.shape[1],len(free)),dtype=int)
    result[free] = np.eye(len(free),dtype=int)
    result[pivots] = -a[:rank,free] % n
    assert not (matrix @ result % n).any()
    return result


def gate():
    rng = np.random.default_rng(2030)
    for _ in range(24):
        n = 5
        deck = rng.permutation(n)
        stride = int(rng.integers(1,n))
        offsets = rng.integers(n,size=3)
        skip = int(rng.integers(8))
        pairs = []
        for i in range(8):
            w = int(rng.integers(n))
            post = int(i >= 4)
            slot = (stride*deck[w]+offsets@[1,post,int(i>skip)])%n
            e = int(np.flatnonzero(deck==slot)[0]) if i!=skip else int(rng.integers(n))
            pairs.append((w,e,post))
        m = equations(pairs,[],skip,stride,n)
        assert not (m @ np.r_[deck,offsets] % n).any()
        b = basis(m,n)
        assert len(set(map(tuple,b[:n])))==n
    # Compare forced label equalities to all assignments on a tiny instance.
    from itertools import product
    m = equations([(0,1,0),(2,1,0),(1,2,1),(1,0,1)],[],3,2,3)
    b = basis(m,3)
    solutions = [s for s in product(range(3),repeat=6) if not (m@ s % 3).any()]
    assert all(np.array_equal(b[i],b[j])==all(s[i]==s[j] for s in solutions)
               for i in range(3) for j in range(3))


if __name__ == '__main__':
    gate()
    src = Path('data/corpus.json')
    panels = json.loads(src.read_bytes())['full']
    e,w,t = (panels[k] for k in ('E5','W4','E2'))
    pairs = [(w[i+1+(i>=66)],e[i],int(i>=66)) for i in range(33,99)]
    freq = Counter(t[39:71])
    starts = [i for i in range(39,70) if freq[t[i]]>1 and freq[t[i+1]]>1]
    ties = [(t[i+35],t[i],t[i+36],t[i+1]) for i in starts]
    surviving = []
    for skip in range(66):
        for stride in range(1,83):
            b = basis(equations(pairs,ties,skip,stride,83),83)
            if len(set(map(bytes,b[:83])))==83:
                surviving.append([skip+33,stride])
    full_ties = [(t[i+35],t[i],t[i+36],t[i+1]) for i in range(39,70)]
    full_survivors = []
    for raw,stride in surviving:
        b = basis(equations(pairs,full_ties,raw-33,stride,83),83)
        if len(set(map(bytes,b[:83])))==83:
            full_survivors.append([raw,stride])
    result = dict(full_survivors=full_survivors,surviving=surviving,checked=66*82,e2_adjacencies=starts,
                  coordinates='raw0 E5 mismatch, E5[33:99) against W4[34:67)+[68:101); weak E2 lag35. All exposed. Filter excludes forced collisions only.',
                  hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=1))
    print(len(surviving),surviving[:50])
