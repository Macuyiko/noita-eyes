"""Fit the folded slot chart and the unknown binary offset history together."""
import hashlib
import itertools
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from affine_stutter_repeats import graph_screen,pack,projections

HERE=Path(__file__).parent
CORPUS=HERE.parent/'data/corpus.json'
ROWS=json.loads(CORPUS.read_bytes())['full']
STARTS=[25,33,21]
PAIRS=[('E1','W1'),('E1','W1'),('E4','E5')]


def chart(rows,a,D,signs):
    j=2 if a==19 else 1
    ms=projections(rows)[:2]+[{rows[p][s+j]:rows[q][s+j]} for s,(p,q) in zip(STARTS,PAIRS)]
    ds=[D*k*pow(a,25-s,83)%83 for s,k in zip(STARTS,signs)]
    tr=[(pow(a,-3,83),0),(pow(a,-5,83),1)]+[(1,d) for d in ds]
    return ms,tr


def solve(rows,a,D,signs,windows,guard,cap,grow=None):
    j=2 if a==19 else 1
    delta=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    ms,tr=chart(rows,a,D,signs)
    sc=graph_screen(dict(enumerate(ms)),dict(enumerate(tr)),83)
    if sc is None:return dict(status='NO')
    pool=IDPool()
    cl=[]
    def atmost(v):
        if len(v)>1:cl.extend(CardEnc.atmost(v,1,vpool=pool).clauses)
    def exactly(v):
        cl.append(v);atmost(v)
    seen={c for p,(l,r) in windows.items() for c in rows[p][l:r]}
    parts=[(v['forms'],[z for z,_ in v['choices']]) for v in sc['components']]
    parts.extend(({u:(1,0)},range(83)) for u in sc['unused'] if u in seen)
    slots=[[] for _ in range(83)]
    domain={}
    occupied=set(sc['fixed'].values())
    for form,opts in parts:
        choices=[]
        for val in opts:
            if any(c not in sc['fixed'] and (m*val+k)%83 in occupied for c,(m,k) in form.items()):continue
            var=pool.id();choices.append(var)
            for c,(m,k) in form.items():
                z=(m*val+k)%83
                domain.setdefault(c,[]).append((var,z))
                slots[z].append(var)
        exactly(choices)
    for vs in slots:atmost(vs)
    heads=[[pool.id() for _ in range(83)] for _ in range(2)]
    for h in range(83):
        cl.append([-heads[0][h],-heads[1][h]])
        if guard:
            for b in (0,1):
                dst=(a*h+b*delta)%83
                for hs in heads:cl.append([-heads[b][h],-hs[dst]])
    phase={};bits={};enable=[]
    for p,(l,r) in windows.items():
        for t in range(l,r+1):
            phase[p,t]=[pool.id() for _ in range(83)]
            exactly(phase[p,t])
        for t in range(l,r):
            bit=pool.id();bits[p,t]=bit
            gating=[]
            if grow and p==grow[0]:
                enable.append(pool.id());gating=[-enable[-1]]
            power=pow(a,t-1,83)
            for k,phi in enumerate(phase[p,t]):
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    cl.append([-phi,skip,phase[p,t+1][(a*k+b*delta)%83]])
                    for var,z in domain[rows[p][t]]:
                        h=(power*z+k)%83
                        cl.append(gating+[-phi,skip,-var,heads[b][h]])
    def link(p,t,q,u,d=0):
        if (p,t) in phase and (q,u) in phase:
            for k,v in enumerate(phase[p,t]):cl.append([-v,phase[q,u][(k+d)%83]])
    for s,(p,q),sign in zip(STARTS,PAIRS,signs):
        link(p,s,q,s)
        for i in range(4):
            if (p,s+i) not in bits or (q,s+i) not in bits:continue
            x,y=bits[p,s+i],bits[q,s+i]
            if i==j:cl.extend([[-x,y],[x,-y]])
            else:cl.extend([[-x if sign==1 else x],[y if sign==1 else -y]])
    link('W1',25,'E2',25)
    link('E4',29,'E5',29)
    link('W1',29,'E2',34,-pow(a,33,83))
    link('E4',21,'W4',21)
    link('E4',68,'W4',71)
    for p in windows:link(next(iter(windows)),1,p,1)
    with Solver(name='cadical195',bootstrap_with=cl) as sat:
        stages=[]
        true=None
        last=0
        for n in (grow[1] if grow else [0]):
            sat.conf_budget(cap)
            ok=sat.solve_limited(assumptions=enable[:n]+[-v for v in enable[n:]])
            stages.append([n,'YES' if ok else 'NO' if ok is False else 'UNKNOWN'])
            if not ok:break
            true=set(sat.get_model());last=n
        if true is None:return dict(status=stages[-1][1],conflicts=sat.accum_stats()['conflicts'],stages=stages)
    q={c:z for c,opts in domain.items() for var,z in opts if var in true}
    assert len(set(q.values()))==len(q)
    assert all((m*q[x]+k)%83==q[y] for mp,(m,k) in zip(ms,tr) for x,y in mp.items())
    hs={};events={};initial={}
    for p,(l,r) in windows.items():
        if grow and p==grow[0]:r=l+last
        k=next(i for i,v in enumerate(phase[p,l]) if v in true)
        initial[p]=k;events[p]=[]
        for t in range(l,r):
            h=(pow(a,t-1,83)*q[rows[p][t]]+k)%83
            b=int(bits[p,t] in true)
            assert hs.setdefault(h,b)==b
            events[p].append(b)
            k=(a*k+b*delta)%83
            assert phase[p,t+1][k] in true
    if guard:assert all((a*h+b*delta)%83 not in hs for h,b in hs.items())
    return dict(status=stages[-1][1],slots=q,heads=hs,events=events,origins=initial,delta=delta,stages=stages)


SMALL={'E1':(25,37),'W1':(25,37),'E2':(25,34),'E4':(21,29),'E5':(21,29)}


def planted():
    rng=random.Random(1725)
    for attempt in range(100):
        a=19 if attempt%2==0 else 35
        j=2 if a==19 else 1
        deck=rng.sample(range(83),83)
        group=[[],[]];reserved=set()
        for b in (0,1):
            for h in rng.sample(range(83),83):
                dst=(a*h+b)%83
                if h==dst or h in reserved or h in group[0]+group[1] or dst in group[0]+group[1]:continue
                group[b].append(h);reserved.add(dst)
                if len(group[b])==6:break
        cls={h:b for b,g in enumerate(group) for h in g}
        words={p:rng.choices(list(cls),k=106) for p in ['E1','W1','E2','E4','E5','W4']}
        words['W1'][:50]=words['E1'][:50]
        words['E2'][:25]=words['E1'][:25]
        words['W4'][:21]=words['E4'][:21]
        words['E5'][:32]=words['E4'][:32]
        for (p,q),s in zip(PAIRS,STARTS):
            for i in range(4):
                if i==j:words[q][s+i]=words[p][s+i]
                else:words[p][s+i],words[q][s+i]=rng.choice(group[0]),rng.choice(group[1])
        words['E2'][34:62]=words['W1'][29:57]
        words['E5'][28]=next(h for h in group[cls[words['E4'][28]]] if h!=words['E4'][28])
        words['W4'][71:105]=words['E4'][68:102]
        rows={};offsets={}
        for p,word in words.items():
            k=0;rows[p]=[0];offsets[p]=[0]
            for t,h in enumerate(word[1:],1):
                offsets[p].append(k)
                z=(h-k)*pow(a,1-t,83)%83
                rows[p].append(deck[z])
                k=(a*k+cls[h])%83
        def intercept(p,s,q,t):return (offsets[p][s]-offsets[q][t])*pow(a,1-t,83)%83
        center=intercept('E4',68,'W4',71)*pow(1-pow(a,-3,83),-1,83)%83
        scale=((pow(a,-5,83)-1)*center+intercept('W1',29,'E2',34))%83
        if not scale:continue
        D=intercept('E1',25+j,'W1',25+j)*pow(scale,-1,83)%83
        sol=solve(rows,a,D,[1,1,1],SMALL,True,10000)
        assert sol['status']=='YES'
        return dict(a=a,D=D,keyHash=hashlib.sha256(bytes(deck+group[0]+group[1])).hexdigest())


def job(case):
    a,D,signs=case
    return solve(ROWS,a,D,signs,SMALL,True,25000)


if __name__=='__main__':
    plant=planted()
    cases=[]
    for a,D,e,f in itertools.product((19,35),range(1,83),(1,-1),(1,-1)):
        signs=[1,e,f]
        ms,tr=chart(ROWS,a,D,signs)
        if pack(ms,tr,1,0,{},[1,0,1,1],False):cases.append((a,D,signs))
    assert len(cases)==12
    with ProcessPoolExecutor(max_workers=6) as pool:out=list(pool.map(job,cases))
    print([(a,D,k,r['status']) for (a,D,k),r in zip(cases,out)],flush=True)
    report=dict(cases=cases,results=out,plant=plant,windows=SMALL,cap=25000,
                scope='raw zero-based half-open. H3/H5 relative maps, three-edit flanked bursts, E2 fork/H5 entry, third burst independent local entry.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [CORPUS,Path(__file__),HERE/'affine_stutter_repeats.py']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report))
