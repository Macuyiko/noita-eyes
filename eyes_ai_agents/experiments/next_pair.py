from column_orbit import *
from pathlib import Path
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
J=P.with_name('late_verify.json')
src=json.loads(J.read_bytes())['results'][-3:]
ends={k:len(r) if k in ('W1','E2') else 50 if k=='E1' else 25 for k,r in D.items()}
eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for g in cells.values() for x in g[1:]]
eq+=[(('E1',i),('W1',i)) for i in [*range(29,33),*range(37,50)]]
def verify(key,events,ext):
    root,move,H=key
    assert sorted(root)==sorted(move)==list(range(83))
    assert 0 in H and len(H)<=37 and all((move[0] if not h else h-1) not in H for h in H)
    M={};trig=[]
    for k,row in D.items():
        rank=[root.index(i) for i in range(83)]
        for t,c in enumerate(row[:ends[k]]):
            a=M[k,t]=rank[c]
            assert a in H
            if a==0:trig.append((k,t))
            rank=[move[j] if a==0 else (j-1)%83 for j in rank]
        if k in ext:assert rank[ext[k]] in H
    assert sorted(trig)==sorted(map(tuple,events)) and all(M[u]==M[v] for u,v in eq)
def build(idx):
    x=src[idx];deck,p0,heads=x['key'];events=x['job'][1]
    s=Cadical195();add=s.add_clause;top=83
    def var():
        nonlocal top
        top+=1
        return top
    def one(opts):
        nonlocal top
        add(opts)
        f=CardEnc.atmost(opts,1,top_id=top)
        top=f.nv;s.append_formula(f.clauses)
    enc=CardEnc.atmost(list(range(1,84)),37,top_id=top,encoding=EncType.cardnetwrk)
    top=enc.nv;s.append_formula(enc.clauses)
    for i in range(1,83):add([-i,-i-1])
    add([1])
    P=[[var() for i in range(83)] for j in range(83)]
    for v in P+list(zip(*P)):one(list(v))
    for j in range(83):add([-P[0][j],-1-j])
    cache={}
    def loc(c,t,hist):
        if not hist:return (deck.index(c)-t)%83
        if hist not in cache:cache[hist]={}
        if c not in cache[hist]:
            u=loc(c,hist[-1],hist[:-1])
            if isinstance(u,int):v=P[u]
            else:
                v=[var() for _ in range(83)];one(v)
                for i,y in enumerate(u):
                    for j,z in enumerate(P[i]):
                        add([-y,-z,v[j]]);add([-y,z,-v[j]])
            cache[hist][c]=v
        v=cache[hist][c];d=t-hist[-1]-1
        return v[d%83:]+v[:d%83]
    def require(a,trig,cond=[]):
        if isinstance(a,int):
            add(cond+[a+1])
            if trig is not None and (a==0)!=trig:add(cond)
        else:
            for j,y in enumerate(a):add(cond+[-y,j+1])
            if trig is not None:add(cond+[a[0] if trig else -a[0]])
    M={};histories={}
    for k,row in D.items():
        h=()
        for i,c in enumerate(row[:ends[k]]):
            b=[k,i] in events
            a=M[k,i]=loc(c,i,h)
            require(a,b)
            if b:h=h+(i,)
        histories[k]=h
    for u,v in eq:
        a,b=M[u],M[v]
        if isinstance(a,int):
            if isinstance(b,int):assert a==b
            else:add([b[a]])
        elif isinstance(b,int):add([a[b]])
        else:
            for g,h in zip(a,b):add([-g,h]);add([g,-h])
    def ask(ext,pinned=False):
        gate=var()
        for k,c in ext.items():require(loc(c,ends[k],histories[k]),None,[-gate])
        pins=[P[i][j] for i,j in enumerate(p0)] if pinned else []
        s.conf_budget(30000)
        ans=s.solve_limited(assumptions=[gate]+pins)
        r={'status':str(ans)}
        if ans:
            model=set(s.get_model())
            key=[deck,[next(j for j,x in enumerate(v) if x in model) for v in P],[i for i in range(83) if 1+i in model]]
            verify(key,events,ext)
            r.update(key=key,sha=sha(json.dumps(key).encode()))
        add([-gate])
        return r
    return s,ask
def test(idx):
    s,ask=build(idx)
    assert ask({},True)['status']=='True'
    cases=[ask({'W3':i,'E4':i}) for i in range(83)]
    single=[ask({k:18}) for k in ('W3','E4')]
    print(idx,Counter(r['status'] for r in cases),cases[18]['status'],[r['status'] for r in single],flush=True)
    s.delete()
    return dict(idx=idx,cases=cases,single=single)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:rec=list(ex.map(test,range(3)))
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (P,C,J,P.with_name('column_orbit.py'),P.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive W1 E2 full, E1 [0,50), others [0,25). Shared W3 and E4 raw25 probes 0..82, then individual 18.',cap=30000,results=rec))+'\n')
