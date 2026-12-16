"""Split the common-state bridge by its nine binary moves; all other chart slots remain free."""
import hashlib
import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.solvers import Solver
from stutter_class_histories import CORPUS,ROWS,chart,graph_screen
from stutter_slot_support import build,supported

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_class_histories.json'


def advance(a,delta,bits,k=0):
    for b in bits:k=(a*k+b*delta)%83
    return k


def fork(a,delta,j,mid,extra):
    west=[1]*4;west[j]=mid
    east=[0]*4;east[j]=mid
    # At raw29/34: a^28*qW + K29 == a^33*(a^-5*qW+1)+K34.
    # Hence K29-K34=a^33 in the normalized chart.
    k=(pow(a,33,83)-advance(a,delta,west)+advance(a,delta,extra))*pow(pow(a,4,83)-pow(a,9,83),-1,83)%83
    assert (advance(a,delta,west,k)-advance(a,delta,extra,k))%83==pow(a,33,83)
    req={}
    for p,bits in [('W1',west),('E1',east),('E2',extra)]:
        x=k
        for t,b in enumerate(bits,25):
            req.setdefault(ROWS[p][t],[]).append((pow(a,t-1,83),x,b))
            x=(a*x+b*delta)%83
    return k,req


def census(case):
    a,D,signs=case
    j=2 if a==19 else 1
    delta=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    ms,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(ms)),dict(enumerate(tr)),83)
    used=set(ROWS['W1'][25:29]+ROWS['E1'][25:29]+ROWS['E2'][25:34])
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)])
                           for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,{},a,delta)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in v if x in live] for c,v in dom.items()}
    records=[]
    gates={}
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        for mid,word in itertools.product((0,1),itertools.product(range(2),repeat=9)):
            k,req=fork(a,delta,j,mid,word)
            assumptions=[]
            for c,values in req.items():
                for power,x,b in values:
                    name=c,power,x,b
                    if name not in gates:
                        v=pool.id();gates[name]=v
                        for root,z in dom[c]:
                            sat.add_clause([-v,-root,heads[b][(power*z+x)%83]])
                    assumptions.append(gates[name])
            if sat.solve(assumptions=assumptions):records.append([mid,''.join(map(str,word)),k])
    return records


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    cases=[c for c,r in zip(data['cases'],data['results']) if r['status']=='YES']
    with ProcessPoolExecutor(max_workers=6) as pool:out=list(pool.map(census,cases))
    for c,r in zip(cases,out):print(c,len(r),len(set(k for m,w,k in r)),flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cases=cases,forks=out,hashes={
        p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (CORPUS,PRIOR,Path(__file__),HERE/'stutter_slot_support.py')})))
