"""Re-fit the deck while testing exact intervening paths of joint local witnesses."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.solvers import Solver
from stutter_slot_support import build,supported
from stutter_class_histories import CORPUS,ROWS,chart,graph_screen

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_joint_blocks.json'


def job(arg):
    case,r,which=arg
    a,D,signs=case;delta=r['delta']
    inp=r['inputs'];orig=r['origins'];hs={int(h):b for h,b in r['heads'].items()}
    starts={'late':68,'west':25,'east':21,'fork':25}
    panels={'late':'E4','west':'W1','east':'E4','fork':'E2'}
    req={};end={}
    def record(p,t,k,b):req.setdefault(ROWS[p][t],[]).append((pow(a,t-1,83),k,b))
    for label,seq in inp.items():
        k=orig[label];gap=0
        for t,h in enumerate(seq,starts[label]):
            b=hs[h];record(panels[label],t,k,b)
            for name,start,other in [('west',25,'E1'),('west',33,'E1'),('east',21,'E5')]:
                if label==name and start<=t<start+4:
                    same=t-start==(2 if a==19 else 1)
                    qb=b if same else 1-b
                    record(other,t,(k+gap)%83,qb)
                    gap=(a*gap+(qb-b)*delta)%83
                    if t==start+3:assert not gap
            if label=='east' and t==28:record('E5',t,k,b)
            k=(a*k+b*delta)%83
        end[label]=k
    # Every listed start and end phase is an absolute offset in the same chart.
    links={
        'E4gap':[('E4',32,68,end['east'],orig['late'])],
        'W4gap':[('W4',21,71,orig['east'],orig['late'])],
        'opening':[('W1',1,25,None,orig['west']),('E4',1,21,None,orig['east'])],
        'fork':[('E2',25,34,orig['west'],None)]}
    paths=links[which]
    if which=='fork':
        k=orig['west']
        for h in inp['west'][:4]:k=(a*k+delta*hs[h])%83
        paths=[('E2',25,34,orig['west'],(k-pow(a,33,83))%83)]
    ms,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(ms)),dict(enumerate(tr)),83)
    needed=set(req)
    for p,l,rr,_,_ in paths:needed.update(ROWS[p][l:rr])
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)])
                           for c in sc['unused'] if c in needed]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,a,delta)
    live=supported(cnf,choices)
    assert live
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in v if x in live] for c,v in dom.items()}
    initial=[]
    allstates=[]
    for p,l,rr,start,finish in paths:
        states=[[pool.id() for _ in range(83)] for t in range(l,rr+1)]
        for vs in states:exactly(vs)
        if start is not None:cnf.append([states[0][start]])
        if finish is not None:cnf.append([states[-1][finish]])
        initial.append(states[0]);allstates.append(states)
        for i,t in enumerate(range(l,rr)):
            bit=pool.id();pw=pow(a,t-1,83)
            for k,phi in enumerate(states[i]):
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    cnf.append([-phi,skip,states[i+1][(a*k+b*delta)%83]])
                    for x,z in dom[ROWS[p][t]]:
                        cnf.append([-phi,skip,-x,heads[b][(pw*z+k)%83]])
    if which=='opening':
        cnf.extend([[-v,w] for v,w in zip(*initial)])
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(180000)
        ok=sat.solve_limited()
        if not ok:return dict(status='NO' if ok is False else 'UNKNOWN')
        true=set(sat.get_model())
    slots={c:z for x,vs in choices if x in true for c,z in vs.items()}
    classes={i:b for b in (0,1) for i,v in enumerate(heads[b]) if v in true}
    assert all((a*h+b*delta)%83 not in classes for h,b in classes.items())
    assert all(classes[(pw*slots[c]+k)%83]==b for c,lst in req.items() for pw,k,b in lst)
    for path,states in zip(paths,allstates):
        p,l,rr,start,finish=path
        k=next(i for i,v in enumerate(states[0]) if v in true)
        for i,t in enumerate(range(l,rr)):
            h=(pow(a,t-1,83)*slots[ROWS[p][t]]+k)%83
            k=(a*k+delta*classes[h])%83
            assert states[i+1][k] in true
        assert k==finish
    return dict(status='YES',slots=slots,heads=classes)


if __name__=='__main__':
    old=json.loads(PRIOR.read_bytes())
    jobs=[(c,r,mode,which) for mode in ('1','2') for c,r in zip(old[mode]['cases'],old[mode]['results'])
          if r['status']=='YES' for which in ('E4gap','W4gap','opening','fork') if which!='fork' or mode=='1']
    with ProcessPoolExecutor(max_workers=6) as pool:
        results=list(pool.map(job,[(c,r,w) for c,r,mode,w in jobs]))
    rec=[dict(case=c,source=mode,bridge=w,**ans) for (c,r,mode,w),ans in zip(jobs,results)]
    print([(x['source'],x['bridge'],x['status']) for x in rec],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=rec,
        scope='Fixed recorded phases and early/late class histories; arbitrary compatible deck and head table. Each bridge tested separately.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (PRIOR,CORPUS,Path(__file__),HERE/'stutter_slot_support.py')})))
