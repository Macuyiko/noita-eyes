"""Fit long repeats jointly, expressing the stutter partner on the same phase."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.solvers import Solver
from stutter_slot_support import build,supported
from stutter_class_histories import CORPUS,ROWS,chart,graph_screen

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_class_histories.json'


def job(args):
    case,mode,*frozen=args
    a,D,signs=case
    ms,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(ms)),dict(enumerate(tr)),83)
    j=2 if a==19 else 1
    delta=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    windows={'late':('E4',68,102),'west':('W1',29 if mode==0 else 25,57)}
    requirements={}
    if frozen:
        start,lateBits=frozen[0]
        k=start
        for i,b in enumerate(lateBits,68):
            requirements.setdefault(ROWS['E4'][i],[]).append((pow(a,i-1,83),k,b))
            k=(a*k+b*delta)%83
        del windows['late']
    if mode>0:windows['east']=('E4',21,32)
    if mode>1:windows['fork']=('E2',25,34)
    seen={c for panel,l,r in windows.values() for c in ROWS[panel][l:r]}
    shadows={}
    forced={}
    if mode:
        for segment,other,start,baseSign in [('west','E1',25,-signs[0]),('west','E1',33,-signs[1]),('east','E5',21,signs[2])]:
            gap=0
            for i in range(4):
                same=i==j
                cb=int(baseSign<0)
                if not same:forced[segment,start+i]=cb
                shadows[segment,start+i]=(ROWS[other][start+i],gap,not same)
                if not same:gap=(a*gap+delta*(1-2*cb))%83
                else:gap=a*gap%83
            assert gap==0
        shadows['east',28]=(ROWS['E5'][28],0,False)
        seen.update(c for c,_,_ in shadows.values())
    parts=list(sc['components'])
    parts.extend(dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in seen)
    pool,cnf,heads,dom,choices,exactly=build(parts,requirements,a,delta)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in v if x in live] for c,v in dom.items()}
    bits={};states={}
    for seg,(panel,l,r) in windows.items():
        for t in range(l,r+1):
            states[seg,t]=[pool.id() for _ in range(83)];exactly(states[seg,t])
        for t in range(l,r):
            power=pow(a,t-1,83);bit=pool.id();bits[seg,t]=bit
            if (seg,t) in forced:cnf.append([bit if forced[seg,t] else -bit])
            reads=[(ROWS[panel][t],0,False)]
            if (seg,t) in shadows:reads.append(shadows[seg,t])
            for k,phi in enumerate(states[seg,t]):
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    cnf.append([-phi,skip,states[seg,t+1][(a*k+b*delta)%83]])
                    for c,gap,opposite in reads:
                        for x,z in dom[c]:
                            cnf.append([-phi,skip,-x,heads[b^opposite][(power*z+k+gap)%83]])
    if mode>1:
        for k in range(83):
            cnf.append([-states['west',25][k],states['fork',25][k]])
            cnf.append([-states['west',29][k],states['fork',34][(k-pow(a,33,83))%83]])
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(180000)
        ok=sat.solve_limited()
        if not ok:return dict(status='NO' if ok is False else 'UNKNOWN',conflicts=sat.accum_stats()['conflicts'])
        true=set(sat.get_model())
    q={c:z for x,vs in choices if x in true for c,z in vs.items()}
    assert len(set(q.values()))==len(q)
    hs={};phases={};pt={}
    for c,req in requirements.items():
        for pw,k,b in req:assert hs.setdefault((pw*q[c]+k)%83,b)==b
    if frozen:
        k,lateBits=frozen[0]
        phases['late']=k
        pt['late']=[]
        for i,b in enumerate(lateBits,68):
            h=(pow(a,i-1,83)*q[ROWS['E4'][i]]+k)%83
            assert h==(pow(a,i+2,83)*q[ROWS['W4'][i+3]]+k)%83
            pt['late'].append(h)
            k=(a*k+delta*b)%83
    for seg,(panel,l,r) in windows.items():
        k=next(i for i,v in enumerate(states[seg,l]) if v in true)
        phases[seg]=k;pt[seg]=[]
        for t in range(l,r):
            b=int(bits[seg,t] in true)
            z=q[ROWS[panel][t]];power=pow(a,t-1,83)
            h=(power*z+k)%83
            assert hs.setdefault(h,b)==b
            if (seg,t) in shadows:
                c,gap,opp=shadows[seg,t]
                other=(power*q[c]+k+gap)%83
                assert hs.setdefault(other,b^opp)==(b^opp)
                assert (h==other)==(not opp and (seg,t)!=('east',28))
            if seg=='late':assert h==(pow(a,t+2,83)*q[ROWS['W4'][t+3]]+k)%83
            if seg=='west' and t>=29:
                kt=(k-pow(a,t+4,83))%83
                assert h==(pow(a,t+4,83)*q[ROWS['E2'][t+5]]+kt)%83
            pt[seg].append(h)
            k=(a*k+b*delta)%83
            assert states[seg,t+1][k] in true
    assert all((a*h+b*delta)%83 not in hs for h,b in hs.items())
    return dict(status='YES',slots=q,heads=hs,origins=phases,inputs=pt,delta=delta)


if __name__=='__main__':
    old=json.loads(PRIOR.read_bytes())
    cases=[c for c,r in zip(old['cases'],old['results']) if r['status']=='YES']
    output={}
    for mode in range(3):
        with ProcessPoolExecutor(max_workers=6) as pool:
            results=list(pool.map(job,[(c,mode) for c in cases]))
        output[str(mode)]=dict(cases=cases,results=results)
        print(mode,[r['status'] for r in results],flush=True)
        cases=[c for c,r in zip(cases,results) if r['status']!='NO']
    output.update(cap=180000,scope='Raw1 time origin. Unknown independent local phases at late E4[68,102), early W1 and early E4; modes 1/2 require stutter PT pattern. Mode 2 adds E2 raw25:34 fork.',
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (PRIOR,CORPUS,Path(__file__),HERE/'stutter_slot_support.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
