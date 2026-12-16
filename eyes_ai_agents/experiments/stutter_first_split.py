"""Exact early cross-panel read test, grouped by the state of the first divergent read."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import numpy as np
from pysat.solvers import Solver
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported
from stutter_card18_joint import NAMES

PRIOR=HERE/'stutter_all_start_census.json'


def screen(job):
    origin,rows=job
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    used=set(req)|set(ROWS['W1'][1:25])|{c for n in NAMES for c in ROWS[n][3:7]}
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,A,DELTA)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in ls if x in live] for c,ls in dom.items()}
    active=[pool.id() for _ in range(4)]
    for i in range(1,4):cnf.append([-active[i],active[i-1]])
    paths={():{origin:None}}
    for i in range(4):
        t=i+3
        for n in NAMES:
            path=tuple(ROWS[n][3:t+1])
            if path in paths:continue
            before=paths[path[:-1]]
            after={k:pool.id() for k in sorted({(A*k+b*DELTA)%83 for k in before for b in (0,1)})}
            exactly(list(after.values()))
            paths[path]=after
            bit=pool.id()
            for k,phi in before.items():
                for b in (0,1):
                    prefix=([-phi] if phi is not None else [])+[bit if not b else -bit]
                    cnf.append(prefix+[after[(A*k+b*DELTA)%83]])
                    for x,z in dom[path[-1]]:
                        h=(pow(A,t-1,83)*z+k)%83
                        cnf.append([-active[i],*prefix,-x,heads[b][h]])
    out=[]
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        gates={}
        for start,w in rows:
            k=start;pins=[]
            for i,c in enumerate(ROWS['W1'][1:25]):
                b=(w>>(23-i))&1
                name=i,k,b
                if name not in gates:
                    g=pool.id();gates[name]=g
                    for x,z in dom[c]:
                        sat.add_clause([-g,-x,heads[b][(pow(A,i,83)*z+k)%83]])
                pins.append(gates[name])
                k=(A*k+b*DELTA)%83
                if i==1:assert k==origin
            assert k==END
            if sat.solve(assumptions=pins+[active[-1]]):
                out.append(7)
            else:
                lo,hi=0,3
                while lo<hi:
                    mid=(lo+hi)//2
                    if sat.solve(assumptions=pins+[active[mid]]):lo=mid+1
                    else:hi=mid
                out.append(lo+3)
    return out


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    grouped=[[] for _ in range(83)]
    indices=[[] for _ in range(83)]
    total=0
    for s,ls in enumerate(data['words']):
        for w in ls:
            k=(A*((A*s+DELTA*(w>>23))%83)+DELTA*((w>>22)&1))%83
            grouped[k].append((s,w));indices[k].append(total);total+=1
    with ProcessPoolExecutor(max_workers=16) as pool:r=list(pool.map(screen,enumerate(grouped)))
    stage=np.zeros(total,dtype=np.uint8)
    for ids,v in zip(indices,r):stage[ids]=v
    assert stage.min()>=3
    starts=np.repeat(np.arange(83),data['counts'])
    known=json.loads((HERE/'stutter_word_refits.json').read_bytes())['cross']
    assert {int(w,2) for w in known}<=set(np.array(data['words'][1])[stage[starts==1]==7].tolist())
    old=np.load(HERE/'stutter_shared_guard.npz')['conditional']
    remain=(stage==7)&old[:,1]
    stats=dict(first_failed=Counter(map(int,stage)),joint_remaining=int(remain.sum()),new_after_guard=int(np.sum((stage<7)&old[:,1])),
               survivors_by_phase=[int(np.sum(remain&(starts==s))) for s in range(83)])
    print(stats['first_failed'],stats['joint_remaining'],stats['new_after_guard'])
    dest=Path(__file__).with_suffix('.npz')
    np.savez_compressed(dest,stage=stage)
    paths=[Path(__file__),PRIOR,CORPUS,HERE/'stutter_shared_guard.npz',HERE/'stutter_word_refits.json',HERE/'stutter_word_census.py',HERE/'stutter_slot_support.py',HERE/'stutter_class_histories.py',dest]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(stats=stats,coords='raw1:25 main, other six raw3:7 share main first two cells; raw6 has three distinct reads; stage7 passes; previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))
