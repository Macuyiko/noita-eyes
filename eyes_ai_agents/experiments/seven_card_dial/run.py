import itertools
import json
import random
import time
from pathlib import Path
import pycryptosat
import encoding as E

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
LAST=[1,2,0,3,4,5,6];FIXED=[13,19,21,42,44,47,49,70]

def sha(p):return __import__('hashlib').sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def true(c,v):return any(v[abs(z)]==(z>0) for z in c)

def preflight():
    allowed=set();checks=0;ss=E.slots(7)
    for p in itertools.permutations(range(7)):
        noninv=any(p[p[i]]!=i for i in range(7))
        for b in (0,1):
            count=sum(E.action(p,t,b)==t for t in ss);checks+=1
            if noninv and count>=8:
                todo=set(range(7));lengths=[]
                while todo:
                    v=min(todo);cycle=[]
                    while v not in cycle:cycle.append(v);todo.remove(v);v=p[v]
                    lengths.append(len(cycle))
                allowed.add((tuple(sorted(lengths)),b))
    assert allowed=={((1,1,1,1,3),0)}
    return dict(actions=checks,admissible=[dict(type=list(t),flip=b) for t,b in sorted(allowed)])

def source(seed,labels):
    rng=random.Random(seed);ss=E.slots(7);fixed=[t for t in ss if E.action(LAST,t)==t]
    todo=set(ss);cycles=[]
    while todo:
        x=min(todo);c=[]
        while x not in c:c.append(x);todo.remove(x);x=E.action(LAST,x)
        if len(c)==3:cycles.append(c)
    a,b=rng.sample(cycles,2)
    chart=dict(zip(FIXED,rng.sample(fixed,8),strict=True));chart.update(zip([51,26,20],a));chart.update(zip([65,54],b[:2]))
    rest=[t for t in ss if t not in chart.values()];rng.shuffle(rest)
    for c in labels:
        if c not in chart:chart[c]=rest.pop()
    ps=[rng.sample(range(7),7) for _ in range(3)]+[LAST]
    patterns=[v for v in itertools.product((0,1),repeat=3) if any(v) and list(v)!=[E.sign(p) for p in ps[:3]]]
    flips=list(rng.choice(patterns));inverse={t:c for c,t in chart.items()};maps=[]
    for p,flip,n in zip(ps,flips,[26,28,27],strict=False):
        eligible=[c for c in labels if E.action(p,chart[c],flip) in inverse]
        maps.append({c:inverse[E.action(p,chart[c],flip)] for c in rng.sample(eligible,n)})
    assert len(maps)==3
    maps.append({**{c:c for c in FIXED},51:26,26:20,65:54})
    return dict(seed=seed,chart=chart,actions=ps,flips=flips+[0],maps=maps)

def fit(name,labels,maps,known=None):
    started=time.monotonic();m=E.build(7,labels,maps,LAST);blob=E.dimacs(m)
    (HERE/(name+'.cnf')).write_bytes(blob);save(name+'.meta.json',{k:v for k,v in m.items() if k!='clauses'})
    if known:
        v=E.assignment(m,known['chart'],known['actions'],known['flips'][:3]);assert all(true(c,v) for c in m['clauses'])
    solver=pycryptosat.Solver(threads=16);t=time.monotonic()
    for c in m['clauses']:solver.add_clause(c)
    boot=time.monotonic()-t;t=time.monotonic();got,v=solver.solve(time_limit=180);native=time.monotonic()-t
    out=dict(name=name,status='SAT' if got is True else 'UNSAT_NATIVE' if got is False else 'UNKNOWN',
             native_seconds=native,bootstrap_seconds=boot,seconds=time.monotonic()-started,
             variables=m['top'],clauses=len(m['clauses']),cnf_sha256=sha(HERE/(name+'.cnf')),
             meta_sha256=sha(HERE/(name+'.meta.json')))
    if got:
        assert all(true(c,v) for c in m['clauses'])
        q={c:tuple(m['slots'][next(i for i,z in enumerate(m['q'][c]) if v[z])]) for c in labels}
        ps=[[next(i for i,z in enumerate(row) if v[z]) for row in g] for g in m['matrices']]+[LAST]
        flips=[int(v[z]) for z in m['twists']]+[0]
        assert len(set(q.values()))==68
        for d,p,b in zip(maps,ps,flips,strict=True):assert all(E.action(p,q[x],b)==q[y] for x,y in d.items())
        save(name+'.model.json',dict(values=list(v),chart=q,actions=ps,flips=flips));out['model_sha256']=sha(HERE/(name+'.model.json'))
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
    pre=preflight();sources=[source(755000+i,labels) for i in range(4)];save('preflight.json',pre);save('sources.json',sources)
    hashes={str(p.relative_to(ROOT)):sha(p) for p in [corpus,HERE/'PLAN.md',HERE/'geometry.py',HERE/'encoding.py',Path(__file__),HERE/'preflight.json',HERE/'sources.json']}
    result=dict(hashes=hashes,labels=labels,maps=actual,phases=[],actual_unrun=True,complete=False);save('result.json',result)
    for i,s in enumerate(sources):
        r=fit(f'source{i}',labels,s['maps'],s);result['phases'].append(r);save('result.json',result)
        if r['status']!='SAT':result['stop']='unknown geometric positive gate failed';break
    else:
        result['actual_unrun']=False;result['phases'].append(fit('actual',labels,actual));result['stop']='actual necessary geometry evaluated'
    result['complete']=True;save('result.json',result)

if __name__=='__main__':main()
