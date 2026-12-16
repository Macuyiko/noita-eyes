import gzip
import itertools
import json
import random
import subprocess
import threading
import time
from hashlib import sha256
from pathlib import Path
import pycryptosat
from pysat.solvers import Solver
import encoding as E

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
LAST=[1,2,0,3,4,5,6]
FIXED=[13,19,21,42,44,47,49,70]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def true(c,v):return any(v[abs(z)]==(z>0) for z in c)

def preflight():
    ss=E.slots(7);inventory={0:set(),1:set()};maxfixed={0:0,1:0}
    for p in itertools.permutations(range(7)):
        noninv=any(p[p[i]]!=i for i in range(7))
        for mode in (0,1):
            count=sum(E.action(p,s,mode)==s for s in ss)
            if noninv:
                maxfixed[mode]=max(maxfixed[mode],count)
                if count>=8:
                    cycles=[];todo=set(range(7))
                    while todo:
                        v=min(todo);c=[]
                        while v not in c:c.append(v);todo.remove(v);v=p[v]
                        cycles.append(len(c))
                    inventory[mode].add(tuple(sorted(cycles)))
    assert inventory=={0:{(1,1,1,1,3)},1:{(1,1,1,1,3)}}
    # Literal prototype: forward/decode/reverse, ordinary and deck-parity readout.
    rng=random.Random(754999);prototype=0;group={tuple(range(7))};queue=list(group)
    generators=[]
    for i,j,k in itertools.combinations(range(1,7),3):
        p=list(range(7));p[0],p[i],p[j],p[k]=p[i],p[j],p[k],p[0];generators.append(p)
    for p in queue:
        for g in generators:
            q=tuple(p[g[i]] for i in range(7))
            if q not in group:group.add(q);queue.append(q)
    assert len(group)==5040
    for mode in (0,1):
        head=rng.sample(range(7),7);prior=None
        for _ in range(512):
            i,j,k=sorted(rng.sample(range(1,7),3));t=(head[i],head[j],head[k])
            if mode and E.sign(head):t=(t[0],t[2],t[1])
            eye=E.rotate(t);assert prior is None or set(prior)!=set(eye)
            raw=eye
            if mode and E.sign(head):raw=(raw[0],raw[2],raw[1])
            locations=sorted(head.index(v) for v in raw)
            assert locations==[i,j,k]
            before=head[:];head[0],head[i],head[j],head[k]=head[i],head[j],head[k],head[0]
            undo=head[:];undo[0],undo[i],undo[j],undo[k]=head[k],head[0],head[i],head[j]
            assert undo==before;prior=eye;prototype+=1
    # Small exhaustive action/orientation identity, independent direct cyclic rotations.
    checks=0
    for p in itertools.permutations(range(4)):
        for t in E.slots(4):
            for mode in (0,1):
                out=E.action(p,t,mode);assert tuple(sorted(out))==tuple(sorted(p[v] for v in t));checks+=1
    return dict(inventory={str(k):[list(x) for x in v] for k,v in inventory.items()},
                max_noninvolution_fixed=maxfixed,prototype_steps=prototype,generated_card_group=len(group),small_actions=checks)

def source(seed,labels,mode):
    rng=random.Random(seed);ss=E.slots(7);fixed=[t for t in ss if E.action(LAST,t)==t]
    cycles=[];todo=set(ss)
    while todo:
        a=min(todo);c=[];v=a
        while v not in c:c.append(v);todo.remove(v);v=E.action(LAST,v)
        if len(c)==3:cycles.append(c)
    a,b=rng.sample(cycles,2);rng.shuffle(a);a=[a[0],E.action(LAST,a[0]),E.action(LAST,E.action(LAST,a[0]))]
    chart={c:t for c,t in zip(FIXED,rng.sample(fixed,8),strict=True)}
    chart.update(dict(zip([51,26,20],a)));chart.update(dict(zip([65,54],b[:2])))
    remaining=[t for t in ss if t not in chart.values()];rng.shuffle(remaining)
    for c in labels:
        if c not in chart:chart[c]=remaining.pop()
    inverse={t:c for c,t in chart.items()};ps=[rng.sample(range(7),7) for _ in range(3)]+[LAST]
    maps=[]
    for p,size in zip(ps[:3],[26,28,27],strict=True):
        candidates=[c for c in labels if E.action(p,chart[c],mode) in inverse]
        assert len(candidates)>=size
        maps.append({c:inverse[E.action(p,chart[c],mode)] for c in rng.sample(candidates,size)})
    maps.append({**{c:c for c in FIXED},51:26,26:20,65:54})
    return dict(seed=seed,mode=mode,chart=chart,actions=ps,maps=maps)

def replay(maps,chart,ps,mode):
    assert len(set(chart.values()))==len(chart)
    for m,p in zip(maps,ps,strict=True):
        assert sorted(p)==list(range(7))
        assert all(E.action(p,chart[a],mode)==chart[b] for a,b in m.items())

def fit(name,labels,maps,known=None):
    start=time.monotonic();m=E.build(7,labels,maps,LAST);blob=E.dimacs(m)
    (HERE/(name+'.cnf')).write_bytes(blob)
    save(name+'.meta.json',{k:v for k,v in m.items() if k!='clauses'})
    if known:
        v=E.assignment(m,known['chart'],known['actions'],known['mode']);assert all(true(c,v) for c in m['clauses'])
    solver=pycryptosat.Solver(threads=16);boot=time.monotonic()
    for c in m['clauses']:solver.add_clause(c)
    boot=time.monotonic()-boot;t=time.monotonic();got,v=solver.solve(time_limit=180);native=time.monotonic()-t
    out=dict(name=name,status='SAT' if got is True else 'UNSAT_NATIVE' if got is False else 'UNKNOWN',
             native_seconds=native,bootstrap_seconds=boot,seconds=time.monotonic()-start,
             variables=m['top'],clauses=len(m['clauses']),cnf_sha256=sha(HERE/(name+'.cnf')),
             meta_sha256=sha(HERE/(name+'.meta.json')))
    if got:
        assert all(true(c,v) for c in m['clauses']);ss=m['slots']
        chart={c:tuple(ss[next(i for i,z in enumerate(m['q'][c]) if v[z])]) for c in labels}
        ps=[[next(i for i,z in enumerate(row) if v[z]) for row in p] for p in m['matrices']]+[LAST]
        mode=int(v[m['mode']]);replay(maps,chart,ps,mode)
        save(name+'.model.json',dict(values=list(v),chart=chart,actions=ps,mode=mode));out['model_sha256']=sha(HERE/(name+'.model.json'))
    save(name+'.json',out);print(name,out['status'],round(native,3),m['top'],len(m['clauses']),flush=True)
    return out

def main():
    assert not (HERE/'result.json').exists(),'no repeat'
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    maps=[dict(zip(full[a][s:e],full[b][t:t+e-s],strict=True)) for a,s,e,b,t in W]
    groups=[{i} for i in range(83)]
    for m in maps:
        for a,b in m.items():
            x=next(g for g in groups if a in g);y=next(g for g in groups if b in g)
            if x is not y:x.update(y);groups.remove(y)
    labels=sorted(max(groups,key=len));assert len(labels)==68
    actual=[{a:b for a,b in m.items() if a in labels} for m in maps]
    pre=preflight();sources=[source(754000+i,labels,i//2) for i in range(4)]
    save('sources.json',sources);save('preflight.json',pre)
    hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'encoding.py',Path(__file__),HERE/'sources.json',HERE/'preflight.json']}
    result=dict(hashes=hashes,labels=labels,maps=actual,phases=[],actual_unrun=True,complete=False)
    save('result.json',result)
    for i,s in enumerate(sources):
        r=fit(f'source{i}',labels,s['maps'],s);result['phases'].append(r);save('result.json',result)
        if r['status']!='SAT':result['stop']='unknown geometry positive gate failed';break
    else:
        result['actual_unrun']=False;r=fit('actual',labels,actual);result['phases'].append(r)
        result['stop']='actual geometry phase completed'
        # Proof production is a separate predeclared phase if native UNSAT.
        if r['status']=='UNSAT_NATIVE':result['proof_required']=True
    result['complete']=True;save('result.json',result)

if __name__=='__main__':main()
