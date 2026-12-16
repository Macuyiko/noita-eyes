"""Check all globally minimum width-37 masks against the actual boundary head."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.optimize import linear_sum_assignment
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
from r3_marker_return_law import Clock,conflict,initial,gapvar,ROOT,HERE


def head_frames(rows,m,k,s,q,landing):
    # All segments with identical previous trigger times have the same deck.
    frames={}
    for row in rows:
        history=();start=0;prev=None
        for t,c in enumerate(row):
            if history not in frames:frames[history]=np.ones((83,83),dtype=bool)
            domain=frames[history]
            if t==start and prev is not None:
                if landing is None:domain[prev,:k]=False
                else:domain[prev]&=np.arange(83)==landing
            slots=(np.arange(83)-(t-start)*s)%83
            domain[c]&=slots==q if c in m else ((slots<k)&(slots!=q))
            if not domain[c].any():return False
            if c in m:history=history+(t,);start=t+1;prev=c
    for dom in frames.values():
        i,j=linear_sum_assignment(~dom)
        if not dom[i,j].all():return False
    return True


def run(rows):
    k,s=37,38
    clock=Clock(k,s)
    cls=[[v+1 for v in c] for c in clock.intervals(rows)]+initial(rows)
    qset=range(k)
    allowed=[gapvar(d) for d in range(83) if any((q+(d-1)*s)%83>=k for q in qset)]
    cls.extend([allowed]+[[-gapvar(d)] for d in range(83) if gapvar(d) not in allowed])
    cls.extend([[-a,-b] for a,b in combinations(allowed,2)])
    cls+=CardEnc.atmost(list(range(1,84)),bound=6,top_id=166,encoding=EncType.seqcounter).clauses
    masks=[]
    with Solver(name='cadical195',bootstrap_with=cls) as sat:
        while sat.solve():
            sol=sat.get_model()
            m={v-1 for v in sol if 1<=v<=83}
            residue=next(v-84 for v in sol if 84<=v<=166)
            bad=conflict(rows,m,residue) or clock.validate(rows,m)
            if bad:sat.add_clause(bad);continue
            heads=[q for q in qset if head_frames(rows,m,k,s,q,None)]
            true=[]
            for q in heads:
                for land in range(k,83):
                    if head_frames(rows,m,k,s,q,land):true.append([q,land])
            masks.append(dict(mask=sorted(m),heads=heads,landings=true))
            sat.add_clause([-v-1 for v in m])
    return masks


def main():
    src=ROOT/'data/corpus.json'
    full=json.loads(src.read_bytes())['full'];rows=list(full.values())
    assert sum(map(len,rows))==1036
    masks=run(rows)
    print('masks',len(masks),'head feasible',sum(bool(x['heads']) for x in masks),'landing feasible',sum(bool(x['landings']) for x in masks))
    assert len(masks)==1
    m=set(masks[0]['mask'])
    left,right=full['E1'],full['E3']
    assert [v in m for v in left[:7]]==[v in m for v in right[:7]]
    assert left[7]==right[8]==29 and right[7] not in m and 29 not in m
    rare={0,27}
    rare_first=[next(i for i,c in enumerate(full[p]) if c in rare) for p in ('E1','E2')]
    assert rare_first==[32,78] and full['E1'][32]==full['E2'][78]==0
    paths=[src,Path(__file__),HERE/'r3_marker_return_law.py',HERE/'r3_visible_boundary.py',HERE/'r3_marker_return_law.json']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(masks=masks,staggered_certificate=[["E1",7],["E3",8]],rare_first=rare_first,coords='raw0 shared reset, static mask only on realized trace, complete size<=6 s=38 K=37',
      hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
