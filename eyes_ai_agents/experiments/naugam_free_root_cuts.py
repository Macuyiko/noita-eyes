"""Extend fixed tapes by assigning every unseen root card and varying the entry cut."""
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import random

root = Path(__file__).resolve().parents[1]


def scan(row,key,pinned,n,d,s,k,m,limit):
    free = [j for j,c in enumerate(key) if c not in pinned]
    assigned = {c:j for j,c in enumerate(key) if c in pinned}
    # Token j is the card initially at slot j in the fitted root, whatever its name.
    # Physical location is current token position plus cut plus t*s.
    pos = [(j*m)%n for j in range(n)]
    slots = [0]*n
    for j,p in enumerate(pos):
        slots[p]=j
    masks = [sum(1<<a for a in range(n) if (a+p)%n<k) for p in range(n)]
    branches=0
    best=-1
    example=None
    capped=False
    def visit(t,available,phases):
        nonlocal branches,best,example,capped
        if t>best:
            best=t
            example=dict(cut=(phases & -phases).bit_length()-1,
                         named={c:j for c,j in assigned.items() if c not in pinned})
        if t==len(row) or capped:
            return
        c=row[t]
        known=c in assigned
        for token in ([assigned[c]] if known else available):
            p=pos[token]
            remaining=phases & masks[(p+t*s)%n]
            if not remaining:
                continue
            if not known:
                branches+=1
                if branches>limit:
                    capped=True
                    return
                assigned[c]=token
            q=(p+d)%n
            other=slots[q]
            slots[p],slots[q]=other,token
            pos[token],pos[other]=q,p
            visit(t+1,available if known else [j for j in available if j!=token],remaining)
            slots[p],slots[q]=token,other
            pos[token],pos[other]=p,q
            if not known:
                del assigned[c]
            if best==len(row) or capped:
                return
    visit(0,free,(1<<n)-1)
    return dict(depth=best,capped=capped,branches=branches,example=example)


def replay(row,key,n,d,s,k,m,cut):
    deck=[0]*n
    for j,c in enumerate(key):
        deck[(j*m+cut)%n]=c
    for t,c in enumerate(row):
        i=deck.index(c)
        if i>=k:
            return t
        j=(i+d)%n
        deck[i],deck[j]=deck[j],deck[i]
        deck=deck[-s:]+deck[:-s]
    return len(row)


def validate():
    rng=random.Random(1965001)
    for _ in range(120):
        n=7
        key=rng.sample(range(n),n)
        fixed=set(key[:3])
        m=rng.randrange(1,n)
        row=rng.choices(range(n),k=12)
        result=scan(row,key,fixed,n,2,1,3,m,100000)
        oracle=max(replay(row,key[:3]+list(p),n,2,1,3,m,a)
                   for p in permutations(key[3:]) for a in range(n))
        assert result['depth']==oracle and not result['capped']


if __name__=='__main__':
    validate()
    src=root/'data/corpus.json'
    base=Path(__file__).with_name('naugam_joint_reunion_repair.json')
    key=json.loads(base.read_bytes())['result']['key']
    rows=json.loads(src.read_bytes())['full']
    pinned=set(rows['E1'][1:]+rows['W1'][1:])
    results={}
    for name,row in rows.items():
        if name in ('E1','W1'):
            continue
        results[name]={}
        for m in (1,82):
            result=scan(row[1:],key,pinned,83,33,8,41,m,100000)
            proof=result['example']
            placed={**{j:c for j,c in enumerate(key) if c in pinned},
                    **{j:c for c,j in proof['named'].items()}}
            missing=iter(sorted(set(key)-set(placed.values())))
            completion=[placed[j] if j in placed else next(missing) for j in range(83)]
            assert replay(row[1:result['depth']+1],completion,83,33,8,41,m,proof['cut'])==result['depth']
            results[name][m]=result
        print(name,[(v['depth'],v['branches'],v['capped']) for v in results[name].values()])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='All raw[1,end), external first eye, separate affine cut at entry only, unchanged D33 S8 K41; prefixes fitted retrospectively.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (src,base,Path(__file__))}),indent=1))
