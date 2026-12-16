"""Independent co-rotating one-card census, affine symmetries and fixed-root SAT controls."""
from hashlib import sha256
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from pysat.solvers import Minisat22
from scipy.optimize import linear_sum_assignment
from naugam_guarded_header_prefix import prefix_formula

here=Path(__file__).parent
src=here.parent/'data/corpus.json'


def prefix_edges(rows):
    nodes={():0}
    members={}
    for i,row in enumerate(rows):
        prefix=()
        for c in row:
            next_prefix=prefix+(c,)
            if next_prefix not in nodes: nodes[next_prefix]=len(nodes)
            members.setdefault(next_prefix,set()).add(i)
            prefix=next_prefix
    return [(nodes[p[:-1]],nodes[p],len(p)-1,p[-1],sorted(members[p]))
            for p in sorted(members,key=len,reverse=True)]


@njit
def backward(edges,masks,d,s):
    allbits=np.uint64(0xffffffffffffffff)
    roots=np.full((len(edges)+1,83,2),allbits,np.uint64)
    for idx in range(len(edges)):
        parent,child,t,c=edges[idx]
        ownblock=c//64
        ownbit=np.uint64(1)<<np.uint64(c%64)
        size=masks[idx].sum()
        for x in range(83):
            p=(x-d)%83
            can_read=masks[idx,(x+t*s)%83]
            can_push=masks[idx,(p+t*s)%83]
            can_stay=size>int(can_read)+int(can_push)
            for block in range(2):
                stationary=roots[child,x,block] if can_stay else np.uint64(0)
                pushed=roots[child,p,block] if can_push else np.uint64(0)
                result=stationary|pushed
                if block==ownblock:
                    emitted=roots[child,(x+d)%83,block] if can_read else np.uint64(0)
                    result=(result & ~ownbit)|(emitted & ownbit)
                roots[parent,x,block]&=result
    return roots[0]


def masks_for(edges,cuts,k):
    meta=np.array([r[:4] for r in edges])
    masks=np.array([[all((x+cuts[i])%83<k for i in ids) for x in range(83)]
                    for _,_,_,_,ids in edges],dtype=np.bool_)
    return meta,masks


def admitted(prepared,d,s):
    root=backward(*prepared,d,s)
    bits=np.arange(83,dtype=np.uint64)
    available=((root[:,bits//64]>>(bits%64)) & np.uint64(1)).astype(np.int8)
    x,y=linear_sum_assignment(-available)
    return available[x,y].sum()==83


def fixed_root_checks(rng):
    for case in range(24):
        k=rng.randrange(34,42)
        d=rng.randrange(1,83)
        s=(k-d)%83
        key=rng.sample(range(83),83)
        cuts=[0,1,2]
        rows=[]
        common=[rng.randrange(k-2) for _ in range(3)]
        for cut in cuts:
            deck=key.copy()
            row=[]
            for h in common+[rng.randrange(k)-cut for _ in range(7)]:
                i=h%83
                row.append(deck[i])
                j=(i+d)%83
                deck[i],deck[j]=deck[j],deck[i]
                if s:deck=deck[-s:]+deck[:-s]
            rows.append(row)
        if case%2:
            rows[1][0]=key[k+2] # outside the shifted read window in the pinned root
        cnf,ids=prefix_formula(rows,cuts,d,s,k,10)
        if any(key.index(c) not in xs for c,xs in ids.items()):
            ok=False
        else:
            with Minisat22(bootstrap_with=cnf) as solver:
                ok=solver.solve(assumptions=[xs[key.index(c)] for c,xs in ids.items()])
        assert ok==(case%2==0)


if __name__=='__main__':
    base=here/'naugam_all_guarded_header_cuts.json'
    old=json.loads(base.read_bytes())['results']
    raw=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in raw.values()]
    headers=[r[0] for r in raw.values()]
    long=prefix_edges(rows)
    short=prefix_edges([r[:24] for r in rows])
    counts={'prefix':0,'full':0,'open':0}
    for k in range(1,42):
        for a in range(1,83):
            cuts=[a*(h-headers[0])%83 for h in headers]
            # Translate the nine points as a set; test inclusion in [0,k).
            first=any(all((q+x)%83<k for q in cuts) for x in range(83))
            assert first==(str(k) in old and str(a) in old[str(k)])
            if not first:continue
            head=masks_for(short,cuts,k)
            body=masks_for(long,cuts,k)
            for d in range(1,83):
                s=(k-d)%83
                outcome='prefix' if not admitted(head,d,s) else ('full' if not admitted(body,d,s) else 'open')
                assert d in old[str(k)][str(a)][outcome],(k,d,a,outcome)
                counts[outcome]+=1
    fixed_root_checks(random.Random(1973001))
    # D=0: a repeated cipher card at lag82 is shifted to an adjacent position
    # in the S-cycle, which cannot also be read under the universal guard.
    assert raw['E3'][20]==raw['E3'][102]==47
    # At maximum width every independent set on the 83-cycle has forty
    # gaps of two and one gap of three, hence is an arithmetic progression.
    for delta in range(1,83):
        heads=[(2*delta*t)%83 for t in range(41)]
        assert not set(heads)&{(h+delta)%83 for h in heads}
        assert {(h*pow(2*delta,-1,83))%83 for h in heads}==set(range(41))
    paths=(src,base,Path(__file__),here/'naugam_guarded_header_prefix.py')
    print(counts,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(independent_counts=counts,
        fixed_root_controls=24,first_eye=66,pure_rotation_E3=[20,102,47],
        coords='All raw[1,end), external numeric headers, independent unary transitions and root matching; fixed-root controls on exact-SAT encoding.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
