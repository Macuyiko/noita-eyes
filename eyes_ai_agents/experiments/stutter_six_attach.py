"""Refit every coordinate under a frozen six-panel class schedule, then attach the main branch."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
from pysat.solvers import Solver
from stutter_six_origins import A,D,SIGNS,MID,FORK,END,DELTA,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported,replay,NAMES,KEY

PRIOR=HERE/'stutter_six_origins.json'


def attach(rec):
    stop=rec['stop'];origin=rec['k0']
    srcq={int(c):z for c,z in rec['q'].items()}
    srchs={int(h):b for h,b in rec['heads'].items()}
    rows={n:list(v) for n,v in ROWS.items()}
    if rec['control']:
        for i,n in enumerate(NAMES):rows[n][25:]=ROWS[NAMES[(i+1)%6]][25:]
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    for n in NAMES:
        k=origin
        for t,c in enumerate(rows[n][3:stop],3):
            p=pow(A,t-1,83)
            b=srchs[(p*srcq[c]+k)%83]
            cond=(p,k,b)
            if cond not in req.setdefault(c,[]):req[c].append(cond)
            k=(A*k+b*DELTA)%83
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    used=set(req)|set(rows['W1'][1:25])
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,A,DELTA)
    live=supported(cnf,choices)
    assert live
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in ls if x in live] for c,ls in dom.items()}
    use_init=pool.id()
    init={}
    for b0 in (0,1):
        for b1 in (0,1):
            k2=(origin-b1*DELTA)*pow(A,-1,83)%83
            k1=(k2-b0*DELTA)*pow(A,-1,83)%83
            v=pool.id();init[v]=k1
            for t,k,b in [(1,k1,b0),(2,k2,b1)]:
                for x,z in dom[rows['W1'][t]]:
                    cnf.append([-use_init,-v,-x,heads[b][(pow(A,t-1,83)*z+k)%83]])
    exactly(list(init))
    back=[{END}]
    for _ in range(22):back.append({(k-b*DELTA)*pow(A,-1,83)%83 for k in back[-1] for b in (0,1)})
    before={origin:pool.id()}
    cnf.append(list(before.values()))
    active=[]
    for t,c in enumerate(rows['W1'][3:25],3):
        enabled=pool.id();active.append(enabled)
        ks={(A*k+b*DELTA)%83 for k in before for b in (0,1)}&back[24-t]
        after={k:pool.id() for k in sorted(ks)}
        exactly(list(after.values()))
        bit=pool.id()
        for k,phi in before.items():
            for b in (0,1):
                prefix=[-phi,bit if not b else -bit]
                dest=(A*k+b*DELTA)%83
                if dest not in after:cnf.append(prefix);continue
                cnf.append(prefix+[after[dest]])
                for x,z in dom[c]:cnf.append(prefix+[-enabled,-x,heads[b][(pow(A,t-1,83)*z+k)%83]])
        before=after
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(30000)
        ok=sat.solve_limited(assumptions=[use_init]+active)
        res=dict(k3=origin,stop=stop,control=rec['control'],status='YES' if ok else 'NO' if ok is False else 'UNKNOWN')
        if ok:
            true=set(sat.get_model())
            k1=next(k for v,k in init.items() if v in true)
            q={c:z for x,vs in choices if x in true for c,z in vs.items()}
            q.update(zip(sorted(set(range(83))-q.keys()),sorted(set(range(83))-set(q.values())),strict=True))
            hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
            assert all((A*h+b*DELTA)%83 not in hs for h,b in hs.items())
            assert all(q[v]==(mul*q[u]+shift)%83 for m,(mul,shift) in zip(maps,tr) for u,v in m.items())
            assert all(hs[(p*q[c]+k)%83]==b for c,lst in req.items() for p,k,b in lst)
            length={}
            for n,row in rows.items():
                k=k1;bits=[]
                for t,c in enumerate(row[1:],1):
                    h=(pow(A,t-1,83)*q[c]+k)%83
                    if h not in hs:break
                    bits.append(hs[h]);k=(A*k+hs[h]*DELTA)%83
                    if t==2:assert k==origin
                    if n=='W1' and t==24:assert k==END
                replay(row[1:1+len(bits)],q,A,DELTA,k1,bits,1,hs)
                assert len(bits)>={'E1':28,'W1':28,'E2':33}.get(n,stop-1)
                length[n]=len(bits)
            res.update(start=k1,q=q,heads=hs,length=length)
        def ask(pins):
            sat.conf_budget(30000)
            v=sat.solve_limited(assumptions=pins)
            return 'YES' if v else 'NO' if v is False else 'UNKNOWN'
        res['first_two']=ask([use_init])
        res['main_without_first_two']=ask(active)
        prefix=[]
        for t in (3,6,9,12,16,20,24):
            status=ask([use_init]+active[:t-2])
            prefix.append([t,status])
            if status=='NO':break
        res['prefix']=prefix
        return res


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())['records']
    rec=dict(KEY)
    k=rec['start']
    for t in (1,2):k=(A*k+DELTA*rec['heads'][str((pow(A,t-1,83)*rec['q'][str(ROWS['W1'][t])]+k)%83)])%83
    rec.update(k0=k,control=False,stop=25)
    jobs=[rec]+[r for r in data if r['status']=='YES' and not r['relax'] and r['stop']==26]
    with ProcessPoolExecutor(max_workers=12) as pool:r=list(pool.map(attach,jobs))
    print(r[0]['status'],[Counter(v['status'] for v in r[1:] if v['control']==c) for c in (False,True)])
    files=[Path(__file__),PRIOR,CORPUS,HERE/'stutter_six_origins.py',HERE/'stutter_start_phases.json',HERE/'stutter_slot_support.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=r,coords='raw1:26 all nine and fitted N1734 fork; qualifying six-panel histories retained; earlier positive raw1:25',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

