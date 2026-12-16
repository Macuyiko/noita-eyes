"""Exact repeated-trigger case and complete structurally guarded stride domain."""
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from collections import Counter
import hashlib,json,random
from pathlib import Path
import r3_e2_single_boundary as model
from r3_e2_single_boundary import ROOT,HERE


def physical(n,k,s,q,d,g,w):
    out=[]
    for h in w:
        out.append(d[h])
        d=[d[i] for i in g] if h==q else d[s:]+d[:s]
    return out


def oracle(row,n,k,s,j):
    for q in range(k):
        if any((h-s)%n<k for h in range(k) if h!=q):continue
        for perm in permutations(range(n)):
            for g in permutations(range(n)):
                if g.index(q)<k:continue
                d=perm
                word=[]
                for t,c in enumerate(row):
                    h=d.index(c)
                    if h>=k or (h==q)!=(t in (j,35+j)):break
                    word.append(h)
                    d=tuple(d[i] for i in g) if h==q else d[s:]+d[:s]
                else:
                    if word[:32]==word[35:]:return True
    return False


def controls():
    rng=random.Random(143301);n=5;k=3
    old=model.N
    model.N=n;counts=Counter()
    try:
        for j in (0,1,17,31):
            for s,q in ((2,2),(3,0)):
                d=rng.sample(range(n),n);g=rng.sample(range(n),n)
                h=g.index(q);g[h],g[-1]=g[-1],g[h]
                w=rng.choices([h for h in range(k) if h!=q],k=35);w[j]=q
                row=physical(n,k,s,q,d,g,w+w[:32])
                for case in (row,row[:33]+[(row[33]+1)%n]+row[34:]):
                    expected=oracle(case,n,k,s,j)
                    assert bool(model.solve(case,k,s,j,inside=True))==expected
                    counts[str(expected)]+=1
    finally:model.N=old
    return counts


def task(job):
    row,k,s=job
    out={}
    for j in [None,*range(35)]:
        w=model.solve(row,k,s,j,inside=j is not None and j<32)
        if w:out[str(j)]=w
    return k,s,out


def main():
    tests=controls()
    src=ROOT/'data/corpus.json';raw=json.loads(src.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    row=raw['E2'][39:106]
    jobs=[(row,k,s) for k in range(2,43) for s in range(k-1,42)]
    cases=[];witness={}
    with ProcessPoolExecutor(max_workers=10) as pool:
        for k,s,out in pool.map(task,jobs,chunksize=3):
            cases.append([k,s,list(out)])
            for j,w in out.items():
                typ='zero' if j=='None' else ('gap' if int(j)>=32 else 'inside')
                witness.setdefault((k,typ),w)
    for k in (26,27,37,41,42):
        vals=[(s,js) for width,s,js in cases if width==k and js]
        print(k,vals,flush=True)
    print('minima',{t:min(k for k,u in witness if u==t) for t in ('zero','gap','inside')},tests)
    paths=[src,Path(__file__),HERE/'r3_e2_single_boundary.py']
    out=dict(cases=cases,witnesses={str(key):w for key,w in witness.items()},tiny_oracle=tests,
        coords='E2 raw[39,106); j=0..31 repeats at j+35; j=32..34 once; j=None never. Local indices plus39. Retrospective.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':main()
