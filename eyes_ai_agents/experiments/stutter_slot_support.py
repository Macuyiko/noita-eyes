"""Exact supported chart placements; condition late-history recovery on early reads."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from stutter_class_histories import CORPUS,ROWS,chart,graph_screen

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_class_passages.json'


def build(forms,req,a,delta):
    pool=IDPool()
    clauses=[]
    def atmost(v):
        if len(v)>1:clauses.extend(CardEnc.atmost(v,1,vpool=pool).clauses)
    def exactly(v):
        clauses.append(v)
        atmost(v)
    heads=[[pool.id() for _ in range(83)] for _ in range(2)]
    slots=[[] for _ in range(83)]
    fixed={c:(m*v['choices'][0][0]+k)%83 for v in forms if len(v['choices'])==1 for c,(m,k) in v['forms'].items()}
    occupied=set(fixed.values())
    domain={}
    choices=[]
    for v in forms:
        opts=[]
        for root,mask in v['choices']:
            vals={c:(m*root+k)%83 for c,(m,k) in v['forms'].items()}
            if any(c not in fixed and z in occupied for c,z in vals.items()):continue
            marks={}
            valid=True
            for c,z in vals.items():
                for power,k,b in req.get(c,()):
                    h=(power*z+k)%83
                    if marks.setdefault(h,b)!=b:valid=False
            if not valid or any((a*h+b*delta)%83 in marks for h,b in marks.items()):continue
            x=pool.id()
            opts.append(x)
            choices.append((x,vals))
            for h,b in marks.items():clauses.append([-x,heads[b][h]])
            for c,z in vals.items():
                slots[z].append(x)
                domain.setdefault(c,[]).append((x,z))
        exactly(opts)
    for vals in slots:atmost(vals)
    for h in range(83):
        clauses.append([-heads[0][h],-heads[1][h]])
        for b in (0,1):
            x=(a*h+b*delta)%83
            for hs in heads:clauses.append([-heads[b][h],-hs[x]])
    return pool,clauses,heads,domain,choices,exactly


def supported(clauses,choices):
    live=set()
    remaining={x for x,v in choices}
    with Solver(name='cadical195',bootstrap_with=clauses) as solver:
        while remaining:
            x=min(remaining)
            if solver.solve(assumptions=[x]):
                hits=remaining.intersection(solver.get_model())
                assert x in hits
                live.update(hits);remaining-=hits
            else:remaining.remove(x)
    return live


def run(job):
    case,r,length,kind=job
    a,D,signs=case;delta=r['delta']
    maps,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    req={}
    if kind!='maps':
        for p,ev in r['events'].items():
            if p=='lateE4':continue
            l=21 if p in ('E4','E5') else 25
            k=r['origins'][p]
            for t,b in enumerate(ev,l):
                req.setdefault(ROWS[p][t],[]).append((pow(a,t-1,83),k,b))
                k=(a*k+b*delta)%83
    forms=list(sc['components'])
    forms.extend(dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in req)
    pool,cnf,heads,dom,choices,exactly=build(forms,req,a,delta)
    live=supported(cnf,choices)
    domains={c:[(x,z) for x,z in seq if x in live] for c,seq in dom.items()}
    assert all(domains.values())
    orig={int(c):z for c,z in r['slots'].items()}
    assert all(orig[c] in [z for _,z in seq] for c,seq in domains.items())
    result=dict(case=case,kind=kind,trained=length,fixedBefore=len(sc['fixed']),
                fixedAfter=sum(len(v)==1 for v in domains.values()),knownLabels=len(domains),
                sizes={c:len(v) for c,v in domains.items()})
    cnf.extend([[-x] for x,v in choices if x not in live])
    states=[[pool.id() for _ in range(83)] for t in range(35)]
    for vs in states:exactly(vs)
    bits=[pool.id() for _ in range(34)]
    expected=r['events'].get('lateE4',[])
    pins=[states[0][r['origins']['lateE4']]] if expected else []
    pins += [bits[i] if b else -bits[i] for i,b in enumerate(expected)]
    for i,bit in enumerate(bits):
        power=pow(a,67+i,83)
        for k,phi in enumerate(states[i]):
            for b in (0,1):
                skip=bit if b==0 else -bit
                cnf.append([-phi,skip,states[i+1][(a*k+b*delta)%83]])
                for x,z in domains[ROWS['E4'][68+i]]:
                    cnf.append([-phi,skip,-x,heads[b][(power*z+k)%83]])
    statuses=[]
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        for assumed in ([pins,[]] if pins else [[]]):
            sat.conf_budget(200000)
            ok=sat.solve_limited(assumptions=assumed)
            statuses.append('YES' if ok else 'NO' if ok is False else 'UNKNOWN')
            if ok:
                true=set(sat.get_model())
                q={c:z for x,vals in choices if x in true for c,z in vals.items()}
                hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
                start=next(i for i,v in enumerate(states[0]) if v in true)
                assert len(set(q.values()))==len(q)
                assert all((a*h+b*delta)%83 not in hs for h,b in hs.items())
                assert all(hs[(power*q[c]+k)%83]==b for c,lst in req.items() for power,k,b in lst)
                words=[]
                for p,l in [('E4',68),('W4',71)]:
                    k=start;word=[]
                    for t in range(l,l+34):
                        h=(pow(a,t-1,83)*q[ROWS[p][t]]+k)%83
                        word.append(h);k=(a*k+hs[h]*delta)%83
                    words.append(word)
                assert words[0]==words[1]
                result.update(slots=q,heads=hs,latePhase=start,lateWord=words[0])
                break
    result['attempts']=statuses
    return result


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    jobs=[]
    for case,r in zip(data['False']['cases'],data['False']['results']):
        jobs.extend([(case,r,0,'maps'),(case,r,0,'core')])
    for case,r in zip(data['True']['cases'],data['True']['results']):
        if r.get('events',{}).get('lateE4'):
            jobs.append((case,r,len(r['events']['lateE4']),'core'))
    with ProcessPoolExecutor(max_workers=6) as pool:
        results=list(pool.map(run,jobs))
    print([(r['kind'],r['fixedAfter'],r.get('attempts',[])) for r in results],flush=True)
    dest=Path(__file__).with_suffix('.json')
    dest.write_text(json.dumps(dict(results=results,scope='Prior N1725 early class sequences and entry offsets frozen for core runs. H3 entry free in final solve. Full H3 and H5 target previously exposed.',
                                   hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (CORPUS,PRIOR,Path(__file__),HERE/'stutter_class_histories.py')})))
