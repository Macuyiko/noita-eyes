"""Partition the unrestricted nine-panel join by its starting phase."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
from pysat.solvers import Solver
from stutter_opening_layouts import CORPUS,ROWS,chart,fork,graph_screen,replay
from stutter_slot_support import build,supported

HERE=Path(__file__).parent
LAYOUTS=HERE/'stutter_opening_layouts.json'
PREV=HERE/'stutter_opening_refit.json'
REC=json.loads(LAYOUTS.read_bytes())['records'][8]
BUDGET=12000


def run(job):
    start,control,stop=job
    a,D,signs=REC['case']
    mid,word,end=REC['history']
    j=2 if a==19 else 1
    d=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    _,req=fork(a,d,j,mid,list(map(int,word)))
    rows={n:list(v) for n,v in ROWS.items()}
    if control:
        for n in ('W2','W3','E3','W4','E4','E5'):
            rows[n][10:25]=rows[n][14:25]+rows[n][10:14]
    main=tuple(rows['W1'][1:25])
    maps,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    used=set(req).union(main,*[r[1:stop] for r in rows.values()])
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,a,d)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    # End phase known; discard unreachable phases before CNF generation.
    allowed=[{end}]
    for _ in main:
        allowed.append({(k-b*d)*pow(a,-1,83)%83 for k in allowed[-1] for b in (0,1)})
    allowed.reverse()
    phases={():{start:pool.id()}}
    cnf.append([phases[()][start]])
    for t in range(1,25):
        for name,row in rows.items():
            if t>=stop and name!='W1':continue
            path=tuple(row[1:t+1])
            if path in phases:continue
            before=phases[path[:-1]]
            reachable={(a*k+b*d)%83 for k in before for b in (0,1)}
            if path==main[:t]:reachable.intersection_update(allowed[t])
            after={k:pool.id() for k in sorted(reachable)}
            exactly(list(after.values()))
            phases[path]=after
            bit=pool.id()
            for k,phi in before.items():
                for b in (0,1):
                    nxt=(a*k+b*d)%83
                    skip=bit if b==0 else -bit
                    if nxt not in after:
                        cnf.append([-phi,skip])
                        continue
                    target=after[nxt]
                    cnf.append([-phi,skip,target])
                    cnf.append([-target,skip,phi])
                    for x,z in dom[path[-1]]:
                        if x in live:
                            h=(pow(a,t-1,83)*z+k)%83
                            cnf.append([-phi,skip,-x,heads[b][h]])
            for nxt,var in after.items():
                for b in (0,1):
                    pred=(nxt-b*d)*pow(a,-1,83)%83
                    if pred not in before:cnf.append([-var,bit if b==0 else -bit])
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(BUDGET)
        ok=sat.solve_limited()
        res=dict(start=start,control=control,stop=stop,status='YES' if ok else 'NO' if ok is False else 'UNKNOWN',stats=sat.accum_stats())
        if ok:
            true=set(sat.get_model())
            q={c:z for x,vs in choices if x in true for c,z in vs.items()}
            missing=sorted(set(range(83))-q.keys())
            q.update(zip(missing,sorted(set(range(83))-set(q.values())),strict=True))
            hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
            assert all((a*h+b*d)%83 not in hs for h,b in hs.items())
            assert all(q[v]==(mul*q[u]+shift)%83 for m,(mul,shift) in zip(maps,tr) for u,v in m.items())
            assert all(hs[(p*q[c]+k)%83]==b for c,lst in req.items() for p,k,b in lst)
            lengths={}
            for n,row in rows.items():
                bits=[];k=start
                for t,c in enumerate(row[1:],1):
                    h=(pow(a,t-1,83)*q[c]+k)%83
                    if h not in hs:break
                    bits.append(hs[h])
                    k=(a*k+hs[h]*d)%83
                    if n=='W1' and t==24:assert k==end
                replay(row[1:1+len(bits)],q,a,d,start,bits,1,hs)
                assert len(bits)>=max(stop-1,{'W1':28,'E1':28,'E2':33}.get(n,0))
                lengths[n]=len(bits)
            res.update(q=q,heads=hs,lengths=lengths)
        return res


if __name__=='__main__':
    old=json.loads(PREV.read_bytes())['records']
    pos=next(r['start'] for r in old if r['stop']==21 and r['flip']=='free' and not r['control'])
    jobs=[(pos,False,21)]+[(s,c,25) for s in range(83) for c in (False,True)]
    with ProcessPoolExecutor(max_workers=10) as pool:rs=list(pool.map(run,jobs))
    print(rs[0]['status'],[Counter(r['status'] for r in rs[1:] if r['control']==c) for c in (False,True)])
    files=[Path(__file__),CORPUS,LAYOUTS,PREV,HERE/'stutter_opening_layouts.py',HERE/'stutter_fork_cubes.py',HERE/'stutter_slot_support.py',HERE/'stutter_class_histories.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=rs,case=REC['case'],fork=REC['history'],budget=BUDGET,coords='raw1:25 all nine panels, fitted fork raw25:29 and E2 raw25:34, preexposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
