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
    assert 0 in H and len(H)<=37 and sum((move[0] if not h else h-1) in H for h in H)<=1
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
def build(idx,free):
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
    risk=[var() for _ in range(83)];one(risk)
    for i in range(1,83):add([-i,-i-1,risk[i]])
    add([1])
    P=[[var() for i in range(83)] for j in range(83)]
    for v in P+list(zip(*P)):one(list(v))
    for j in range(83):add([-P[0][j],-1-j,risk[0]])
    available=sorted(deck.index(c) for c in free)
    starts={}
    for c in sorted(free):
        starts[c]={h:var() for h in available}
        one(list(starts[c].values()))
    for h in available:one([z[h] for z in starts.values()])
    cache={}
    def loc(c,t,hist):
        if not hist:
            if c not in free:return (deck.index(c)-t)%83
            return [starts[c].get((j+t)%83,0) for j in range(83)]
        if hist not in cache:cache[hist]={}
        if c not in cache[hist]:
            u=loc(c,hist[-1],hist[:-1])
            if isinstance(u,int):v=P[u]
            else:
                v=[var() for _ in range(83)];one(v)
                for i,y in enumerate(u):
                    if not y:continue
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
            for j,y in enumerate(a):
                if y:add(cond+[-y,j+1])
            if not a[0]:
                if trig:add(cond)
                return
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
            else:add([b[a]] if b[a] else [])
        elif isinstance(b,int):add([a[b]] if a[b] else [])
        else:
            for g,h in zip(a,b):
                if g:add([-g,h] if h else [-g])
                if h:add([-h,g] if g else [-h])
    opening=var()
    stop={}
    for k,row in D.items():
        if k in ('W1','E2'):continue
        done=var();add([-done]);stop[k]=[done]
        for t,c in enumerate(row[:limits[k]]):
            a=loc(c,t,())
            require(a,None,[-opening,done])
            z=var();stop[k].append(z)
            if isinstance(a,int):
                if a==0:add([z])
                else:add([done,-z]);add([-done,z])
            else:
                add([-done,z])
                if a[0]:
                    add([-a[0],z]);add([done,a[0],-z])
                else:add([done,-z])
            done=z
    warm=[P[i][j] for i,j in enumerate(p0)]+[starts[c][deck.index(c)] for c in starts]
    s.set_phases(warm)

    add([opening])
    paths={}
    evaluated=set()
    fresh=set()
    def descend(k,h,t):
        key=k,h,t
        if key in paths:return paths[key]
        if len(h)==1 and t==h[0]+1:
            v=var();y,z=stop[k][t-1:t+1]
            add([-v,-y]);add([-v,z]);add([y,-z,v])
            paths[key]=v;return v
        assert False,key
    def grow(k,h,t,c):
        v=descend(k,h,t)
        if (k,h,t) in evaluated:return
        evaluated.add((k,h,t))
        for j in range(1,len(h)+1):fresh.add((h[:j],c))
        a=loc(c,t,h)
        require(a,None,[-v])
        for branch,h2 in [(a[0],h+(t,)),(-a[0],h)]:
            w=var();add([-w,v]);add([-w,branch]);add([-v,-branch,w])
            paths[k,h2,t+1]=w
    def search(budget=30000,bound=600,control=False):
        initial=s.accum_stats()['conflicts'];it=0
        while True:
            it+=1
            r=dict(iterations=it,positions=len(fresh),reads=len(evaluated))
            left=budget-(s.accum_stats()['conflicts']-initial)
            if left<=0 or len(fresh)>bound:return dict(r,status='limit')
            s.conf_budget(left)
            ans=s.solve_limited(assumptions=warm if control else [])
            r.update(conflicts=s.accum_stats()['conflicts']-initial)
            if not ans:return dict(r,status=str(ans))
            model=set(s.get_model())
            solution=deck.copy()
            for c,z in starts.items():
                solution[next(h for h,y in z.items() if y in model)]=c
            move=[next(j for j,x in enumerate(v) if x in model) for v in P]
            H=[i for i in range(83) if 1+i in model]
            key=[solution,move,H]
            verify(key,events,{})
            wrong=False;hist={};fail={}
            for k,row in D.items():
                if k in ('W1','E2'):continue
                b=solution[:];h=()
                for t,c in enumerate(row):
                    a=b.index(c)
                    if a not in H:
                        if t<limits[k]:
                            assert h and (k,h,t) not in evaluated
                            wrong=True
                            for j in range(h[-1]+1,t+1):grow(k,h,j,row[j])
                        break
                    if a==0:
                        if h and t<limits[k]:
                            for j in range(h[-1]+1,t+1):grow(k,h,j,row[j])
                        h=h+(t,);b=[b[move.index(i)] for i in range(83)]
                    else:b=b[1:]+b[:1]
                else:t=len(row)
                hist[k]=[i for i in h if i<limits[k]];fail[k]=t
            if not wrong:return dict(r,status='True',key=key,sha=sha(json.dumps(key).encode()),triggers=hist,fail=fail)
    return s,search
ends={k:len(r) if k in ('W1','E2') else 0 for k,r in D.items()}
eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for g in cells.values() for x in g[1:]]
limits={k:50 if k=='E1' else 25 for k in D}
