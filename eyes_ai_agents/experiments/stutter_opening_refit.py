"""Refit chart, heads and branch histories conditioned only on main opening class word."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.solvers import Solver
from stutter_opening_layouts import CORPUS,ROWS,chart,fork,graph_screen,replay
from stutter_slot_support import build,supported

HERE=Path(__file__).parent
JOIN=HERE/'stutter_opening_join.json'
LAYOUTS=HERE/'stutter_opening_layouts.json'


def run(job):
    idx,rec,seed,stop,control,flip=job
    a,D,signs=rec['case']
    mid,word,end=rec['history']
    j=2 if a==19 else 1
    d=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    _,req=fork(a,d,j,mid,list(map(int,word)))
    q0={int(c):z for c,z in seed['q'].items()}
    hs={int(h):b for h,b in seed['heads'].items()}
    start=seed['start']
    k=start
    wordbits=[]
    for t,c in enumerate(ROWS['W1'][1:25],1):
        p=pow(a,t-1,83)
        b=hs[(p*q0[c]+k)%83]
        wordbits.append(b)
        k=(a*k+b*d)%83

    assert k==end
    free=flip=="free"
    if flip is not None and not free:wordbits[flip]^=1
    k=end
    for b in reversed(wordbits):k=(k-b*d)*pow(a,-1,83)%83
    start=k
    known=[k]
    for t,(c,b) in enumerate(zip(ROWS['W1'][1:25],wordbits),1):
        if not free:req.setdefault(c,[]).append((pow(a,t-1,83),k,b))
        k=(a*k+b*d)%83
        known.append(k)
    assert k==end
    maps,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    rows={n:list(v) for n,v in ROWS.items()}
    if control:
        # Keep the entire fitted opening and all nine raw1:10 prefixes, then
        # rotate only the continuation of the six evaluation panels together.
        for n in ('W2','W3','E3','W4','E4','E5'):
            rows[n][10:25]=rows[n][14:25]+rows[n][10:14]
    used=set(req).union(ROWS["W1"][1:25]).union(*(r[1:stop] for r in rows.values()))
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,a,d)
    live=supported(cnf,choices)
    if not live:
        return dict(seed=idx,flip=flip,stop=stop,control=control,status='NO',stage='main plus fork only')
    cnf.extend([[-x] for x,_ in choices if x not in live])
    main=tuple(rows['W1'][1:25])
    # Store only reachable phases and merge nodes with the same symbol prefix.
    phases={main[:i]:{known[i]:None} for i in range(25)}
    if free:
        phases={():{z:pool.id() for z in range(83)}}
        exactly(list(phases[()].values()))
    for t in range(1,25):
        for row in rows.values():
            if t>=stop and row!=rows["W1"]:continue
            path=tuple(row[1:t+1])
            if path in phases:continue
            before=phases[path[:-1]]
            after={v:pool.id() for v in sorted({(a*k+b*d)%83 for k in before for b in (0,1)})}
            exactly(list(after.values()))
            phases[path]=after
            bit=pool.id()
            for k,phi in before.items():
                for b in (0,1):
                    prefix=([-phi] if phi is not None else [])+[bit if b==0 else -bit]
                    cnf.append(prefix+[after[(a*k+b*d)%83]])
                    for x,z in dom[path[-1]]:
                        if x in live:
                            h=(pow(a,t-1,83)*z+k)%83
                            cnf.append(prefix+[-x,heads[b][h]])
    if free:cnf.append([phases[main][end]])
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(30000)
        ok=sat.solve_limited()
        res=dict(seed=idx,flip=flip,stop=stop,control=control,status='YES' if ok else 'NO' if ok is False else 'UNKNOWN',stats=sat.accum_stats(),
                 forced=sum(sum(x in live for x,_ in terms)==1 for terms in dom.values()),clauses=len(cnf))
        if ok:
            true=set(sat.get_model())
            if free:start=next(z for z,v in phases[()].items() if v in true)
            q={c:z for x,vs in choices if x in true for c,z in vs.items()}
            missing=sorted(set(range(83))-q.keys())
            q.update(zip(missing,sorted(set(range(83))-set(q.values())),strict=True))
            hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
            assert all((a*h+b*d)%83 not in hs for h,b in hs.items())
            for m,(mul,shift) in zip(maps,tr):
                assert all(q[v]==(mul*q[u]+shift)%83 for u,v in m.items())
            for c,values in req.items():
                assert all(hs[(p*q[c]+k)%83]==b for p,k,b in values)
            unread={}
            for n,row in rows.items():
                seq=row[1:]
                k=start
                bits=[]
                for t,c in enumerate(seq,1):
                    h=(pow(a,t-1,83)*q[c]+k)%83
                    if h not in hs:break
                    bits.append(hs[h])
                    k=(a*k+bits[-1]*d)%83
                replay(seq[:len(bits)],q,a,d,start,bits,1,hs)
                assert len(bits)>=max(stop-1,{'W1':28,'E1':28,'E2':33}.get(n,0))
                unread[n]=len(bits)+1
            res.update(q=q,heads=hs,start=start,firstUnread=unread)
        if free:
            # The unrestricted encoding must recover the conditional result
            # when all main phases are supplied as assumptions.
            pins=[phases[main[:t]][known[t]] for t in range(25)]
            sat.conf_budget(30000)
            res['pinned_check']=sat.solve_limited(assumptions=pins)
        return res


if __name__=='__main__':
    cases=json.loads(LAYOUTS.read_bytes())['records']
    src=json.loads(JOIN.read_bytes())['records']
    seeds=[(i,j,key[0][-1]) for i,rs in enumerate(src) for j,key in enumerate(rs) if key[0][-1]]
    jobs=[(j,cases[i],key,stop,control,None) for i,j,key in seeds for stop in range(10,26) for control in ([False] if stop==10 else [False,True])]
    jobs.extend((j,cases[i],key,25,False,flip) for i,j,key in seeds for flip in range(24))
    i,j,key=seeds[0]
    jobs.extend((j,cases[i],key,stop,control,"free") for stop,control in ((21,False),(25,False),(25,True)))
    with ProcessPoolExecutor(max_workers=8) as pool:rs=list(pool.map(run,jobs))
    print([(r['seed'],r['stop'],r['control'],r['status']) for r in rs])
    paths=[CORPUS,JOIN,LAYOUTS,Path(__file__),HERE/'stutter_opening_layouts.py',HERE/'stutter_class_histories.py',HERE/'stutter_fork_cubes.py',HERE/'stutter_slot_support.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=rs,coords='raw1:stop nine panels, same 24 main classes and fork; original windows already seen',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))




