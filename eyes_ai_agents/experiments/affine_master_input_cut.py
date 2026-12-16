"""Check an affine cut rule using exact finite-field displacement recurrences."""
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
import numpy as np
from affine_master_one_west_break import equations, basis

N = 83


def cut_rows(pairs, skip, stride, t, starts, u):
    # A mismatch changes the West minus East phase by u*(head_W-head_E).
    w,e,post = pairs[skip]
    row = np.zeros(N+3,dtype=int)
    row[e] += u
    row[w] -= u*stride
    row[N:] = [-u,-u*post,1]
    rows = [row % N]
    # At tied i,j the head difference begins at zero. It obeys
    # d_next=(1+u)*d + stride_E2*(change in master-slot spacing).
    for left,right in zip(starts,starts[1:]):
        row = np.zeros(N+3,dtype=int)
        for i in range(left,right):
            row *= 1+u
            for card,sign in [(t[i+36],1),(t[i+1],-1),(t[i+35],-1),(t[i],1)]:
                row[card] += sign
            row %= N
        rows.append(row)
    return np.array(rows)


def planted(starts):
    rng = np.random.default_rng(2031)
    for u in range(N):
        master = rng.permutation(N)
        slots = np.argsort(master)
        v = int(rng.integers(N))
        def emit(hs,stride,origin):
            phase = origin
            out = []
            for h in hs:
                out.append(master[(h-phase)*pow(stride,-1,N)%N])
                phase = (phase+u*h+v)%N
            return out
        hs = rng.integers(N,size=66).tolist()
        skip = 34+u%2
        west = hs.copy()
        west[skip] = (hs[skip]+9)%N
        west.insert(33,21)
        a = int(rng.integers(1,N))
        e = emit(hs,1,11)
        w = emit(west,a,17)
        pairs = [(w[i+int(i>=33)],e[i],int(i>=33)) for i in range(66)]
        h2 = rng.integers(N,size=118).tolist()
        for i in starts:
            h2[i+35] = h2[i]
        t = emit(h2,7,31)
        key = np.r_[slots,6,21*u+v,9*u]
        assert not (equations(pairs,[],skip,a,N) @ key % N).any()
        assert not (cut_rows(pairs,skip,a,t,starts,u) @ key % N).any()


def main():
    src = Path('data/corpus.json')
    screen = Path('experiments/affine_master_one_west_break.json')
    p = json.loads(src.read_bytes())['full']
    e,w,t = (p[k] for k in ('E5','W4','E2'))
    counts = Counter(t[39:71])
    starts = [i for i in range(39,71) if counts[t[i]]>1]
    planted(starts)
    pairs = [(w[i+1+(i>=66)],e[i],int(i>=66)) for i in range(33,99)]
    cases = json.loads(screen.read_bytes())['surviving']
    survivors = []
    rejected = Counter()
    for raw,a in cases:
        b = basis(equations(pairs,[],raw-33,a,N),N)
        for u in range(N):
            extra = cut_rows(pairs,raw-33,a,t,starts,u)
            solution = b @ basis(extra @ b % N,N) % N
            if len(set(map(bytes,solution[:N]))) == N:
                survivors.append([raw,a,u])
            else:
                rejected[raw] += 1
    files = [src,screen,Path(__file__),Path(__file__).with_name('affine_master_one_west_break.py')]
    report = dict(cases=len(cases)*N,rejected=rejected,survivors=survivors,plant_seed=2031,
                  checked_plants=N,starts=starts,scope='Raw0. Same N2030 alignment and weak ties; all affine cuts u*h+v, free insertion jump. All exposed.',
                  hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
    print(report['cases'],rejected,len(survivors),survivors[:8])


if __name__ == '__main__':
    main()
