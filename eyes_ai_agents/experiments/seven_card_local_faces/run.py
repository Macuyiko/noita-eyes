import itertools
import json
import random
import time
from pathlib import Path
from hashlib import sha256
import pycryptosat
import encoding as E

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
LASTS=[[1,0,2,3,4,5,6],[1,0,3,2,4,5,6],[1,2,0,3,4,5,6]]
FIXED=[13,19,21,42,44,47,49,70]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def true(c,v):return any(v[abs(z)]==(z>0) for z in c)
def action(p,flips,slot,ts):
    t,b=divmod(slot,2);target=tuple(sorted(p[v] for v in ts[t]))
    return 2*ts.index(target)+(b^flips[t])

def preflight():
    ts=E.triples(7);allowed=set()
    for p in itertools.permutations(range(7)):
        fixed=sum(tuple(sorted(p[v] for v in t))==t for t in ts)
        if p==tuple(range(7)) or fixed<4:continue
        todo=set(range(7));lengths=[]
        while todo:
            v=min(todo);c=[]
            while v not in c:c.append(v);todo.remove(v);v=p[v]
            lengths.append(len(c))
        allowed.add(tuple(sorted(lengths)))
    assert allowed=={(1,1,1,1,1,2),(1,1,1,2,2),(1,1,1,1,3)}
    # Exact prefix-two counter: all states reachable by binary prefixes.
    checks=0
    for bits in itertools.product((0,1),repeat=6):
        u=v=False;valid=True
        for x in bits:
            uu=u or x;vv=v or(u and x)
            clauses=[not u or uu,not x or uu,not uu or u or x,not v or vv,
                     not u or not x or vv,not vv or v or u,not vv or v or x,not v or not x]
            valid &=all(clauses);u,v=uu,vv
        assert valid==(sum(bits)<=2);checks+=1
    return dict(allowed_types=[list(t) for t in sorted(allowed)],counter_prefix_oracles=checks)

def source(seed,labels,case):
    rng=random.Random(seed);ts=E.triples(7);last=LASTS[case]
    target=[ts.index(tuple(sorted(last[v] for v in t))) for t in ts]
    fs=[rng.randrange(2) for _ in ts]
    for i,j in enumerate(target):
        if i==j:fs[i]=0
    todo=set(range(35));basecycles=[]
    while todo:
        i=min(todo);c=[];v=i
        while v not in c:c.append(v);todo.remove(v);v=target[v]
        if len(c)>1:basecycles.append(c)
    # Ensure at least two >=3 output cycles for both observed open paths.
    for c in basecycles[:2]:fs[c[-1]]=1^(sum(fs[i] for i in c[:-1])%2)
    todo=set(range(70));cycles=[];fixed=[]
    while todo:
        s=min(todo);c=[];v=s
        while v not in c:c.append(v);todo.remove(v);v=action(last,fs,v,ts)
        if len(c)==1:fixed.extend(c)
        elif len(c)>=3:cycles.append(c)
    a,b=rng.sample(cycles,2);slots=dict(zip(FIXED,rng.sample(fixed,8),strict=True))
    slots.update(zip([51,26,20],a[:3]));slots.update(zip([65,54],b[:2]))
    rest=[s for s in range(70) if s not in slots.values()];rng.shuffle(rest)
    for c in labels:
        if c not in slots:slots[c]=rest.pop()
    inverse={s:c for c,s in slots.items()}
    ps=[rng.sample(range(7),7) for _ in range(3)]+[last]
    flips=[[rng.randrange(2) for _ in ts] for _ in range(3)]+[fs]
    maps=[]
    for p,f,n in zip(ps[:3],flips[:3],[26,28,27],strict=True):
        eligible=[c for c in labels if action(p,f,slots[c],ts) in inverse]
        maps.append({c:inverse[action(p,f,slots[c],ts)] for c in rng.sample(eligible,n)})
    maps.append({**{c:c for c in FIXED},51:26,26:20,65:54})
    return dict(seed=seed,case=case,chart={c:ts[s//2] for c,s in slots.items()},slots=slots,actions=ps,flips=flips,maps=maps)

def lift(chart,maps,ps,ts):
    slots={};by={}
    for c,T in chart.items():by.setdefault(tuple(T),[]).append(c)
    assert all(len(cs)<=2 for cs in by.values())
    for T,cs in by.items():
        for b,c in enumerate(sorted(cs)):slots[c]=2*ts.index(T)+b
    flips=[]
    for m,p in zip(maps,ps,strict=True):
        f=[None]*len(ts)
        for c,d in m.items():
            assert tuple(sorted(p[v] for v in chart[c]))==tuple(chart[d])
            t,b=divmod(slots[c],2);value=b^(slots[d]%2)
            assert f[t] is None or f[t]==value;f[t]=value
        f=[0 if b is None else b for b in f]
        assert all(action(p,f,slots[c],ts)==slots[d] for c,d in m.items());flips.append(f)
    assert len(set(slots.values()))==len(chart)
    return dict(slots=slots,flips=flips)

def fit(name,labels,maps,last,known=None):
    started=time.monotonic();m=E.build(7,labels,maps,last);blob=E.dimacs(m)
    (HERE/(name+'.cnf')).write_bytes(blob);save(name+'.meta.json',{k:v for k,v in m.items() if k!='clauses'})
    if known:
        v=E.assignment(m,known['chart'],known['actions']);assert all(true(c,v) for c in m['clauses'])
        lift(known['chart'],maps,known['actions'],m['triples'])
    solver=pycryptosat.Solver(threads=16);t=time.monotonic()
    for c in m['clauses']:solver.add_clause(c)
    boot=time.monotonic()-t;t=time.monotonic();answer,v=solver.solve(time_limit=180);native=time.monotonic()-t
    out=dict(name=name,status='SAT' if answer is True else 'UNSAT_NATIVE' if answer is False else 'UNKNOWN',
             seconds=time.monotonic()-started,native_seconds=native,bootstrap_seconds=boot,
             variables=m['top'],clauses=len(m['clauses']),cnf_sha256=sha(HERE/(name+'.cnf')),meta_sha256=sha(HERE/(name+'.meta.json')))
    if answer:
        assert all(true(c,v) for c in m['clauses'])
        chart={c:tuple(m['triples'][next(i for i,z in enumerate(m['q'][c]) if v[z])]) for c in labels}
        ps=[[next(i for i,z in enumerate(row) if v[z]) for row in g] for g in m['matrices']]+[last]
        witness=lift(chart,maps,ps,m['triples'])
        save(name+'.model.json',dict(values=list(v),chart=chart,actions=ps,**witness));out['model_sha256']=sha(HERE/(name+'.model.json'))
    save(name+'.json',out);print(name,out['status'],round(native,3),m['top'],len(m['clauses']),flush=True);return out

def main():
    assert not (HERE/'result.json').exists(),'no repeat'
    corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    maps=[dict(zip(full[a][s:e],full[b][t:t+e-s],strict=True)) for a,s,e,b,t in W]
    groups=[{i} for i in range(83)]
    for m in maps:
        for a,b in m.items():
            x=next(g for g in groups if a in g);y=next(g for g in groups if b in g)
            if x is not y:x.update(y);groups.remove(y)
    labels=sorted(max(groups,key=len));assert len(labels)==68
    actual=[{a:b for a,b in m.items() if a in labels} for m in maps]
    pre=preflight();sources=[source(756000+i,labels,i//2) for i in range(6)]
    save('preflight.json',pre);save('sources.json',sources)
    hashes={str(p.relative_to(ROOT)):sha(p) for p in [corpus,HERE/'PLAN.md',HERE/'encoding.py',Path(__file__),HERE/'preflight.json',HERE/'sources.json']}
    out=dict(hashes=hashes,labels=labels,maps=actual,phases=[],actual_unrun=True,complete=False);save('result.json',out)
    for i,s in enumerate(sources):
        r=fit(f'source{i}',labels,s['maps'],LASTS[s['case']],s);out['phases'].append(r);save('result.json',out)
        if r['status']!='SAT':out['stop']='unknown geometric positive gate failed';break
    else:
        out['actual_unrun']=False
        for i,last in enumerate(LASTS):out['phases'].append(fit(f'actual{i}',labels,actual,last));save('result.json',out)
        out['stop']='all actual necessary cases evaluated'
    out['complete']=True;save('result.json',out)

if __name__=='__main__':main()
