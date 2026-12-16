from fresh_clock import C,ties,components
from pathlib import Path
import json,hashlib,random,itertools
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Cadical195
from pysat.card import CardEnc
P=Path(__file__)
D=json.loads(C.read_bytes())['full']
edges=[(u,v) for u,v,_,b in ties(D) if b]
assert len(edges)==60
def sha(x):return hashlib.sha256(x).hexdigest()
def trial(job):
    start,sign,kind,g=job
    rng=random.Random(2166+start+sign*5)
    A=list(range(1,83))+[0]
    B=A.copy()
    for i in range(3):B[g[i]]=A[g[(i+sign)%3]]
    R={k:r[start:] for k,r in D.items()}
    E=[((k,t-start),(l,u-start)) for (k,t),(l,u) in edges]
    if kind=='free':E=[]
    if kind=='control':
        def f(t):return t if t<49 or t>=97 else 49+(t-49+32)%48
        R={k:[r[f(i)] for i in range(start,len(r))] for k,r in D.items()}
        E=[((k,f(f(t))-start),(l,f(f(u))-start)) for (k,t),(l,u) in edges]
        assert all(R[x][a]==D[k][t] and R[y][b]==D[l][u] for ((x,a),(y,b)),((k,t),(l,u)) in zip(E,edges))
        assert all(x!=y for r in R.values() for x,y in zip(r,r[1:]))
    if kind=='plant':
        root=rng.sample(range(83),83)
        H=rng.sample([h for h in range(1,82,2) if h not in g],37)
        F=[rng.randrange(2) for _ in A]
        M={u:rng.choice(H) for k,r in R.items() for u in [(k,i) for i in range(len(r))]}
        for group in components(E):
            for u in group:M[u]=M[group[0]]
        for k,r in R.items():
            state=root[:]
            for t in range(len(r)):
                h=M[k,t];r[t]=state[h];old=state[:]
                for i,j in enumerate((A,B)[F[h]]):state[j]=old[i]
    s=Cadical195();add=s.add_clause
    top=166
    def var():
        nonlocal top
        top+=1
        return top
    def one(opts):
        nonlocal top
        add(opts)
        enc=CardEnc.atmost(opts,1,top_id=top)
        top=enc.nv;s.append_formula(enc.clauses)
    for i in A:
        add([-1-i,84+i,-1-A[i]])
        add([-1-i,-84-i,-1-B[i]])
    X=[[var() for c in A] for h in A]
    for row in X+list(zip(*X)):one(list(row))
    states={():list(range(83))};src={};memo={};obs={}
    def at(j,c):
        if j<83:return X[j][c]
        if (j,c) not in memo:
            v,l,r=src[j];x=at(l,c);y=at(r,c)
            z=var()
            add([v,-x,z]);add([v,x,-z]);add([-v,-y,z]);add([-v,y,-z])
            memo[j,c]=z
        return memo[j,c]
    for k,row in R.items():
        key=()
        for t,c in enumerate(row):
            st=states[key];key=key+(c,)
            opts=obs[k,t]=[at(j,c) for j in st]
            if key in states:continue
            add(opts);v=var()
            for h,x in enumerate(opts):
                add([-x,h+1]);add([-x,84+h,-v]);add([-x,-84-h,v])
            new=st[-1:]+st[:-1]
            for i in range(3):
                j=83+len(src);src[j]=v,st[g[i]],st[g[(i-sign)%3]];new[A[g[i]]]=j
            states[key]=new
    for u,v in E:
        for x,y in zip(obs[u],obs[v]):add([-x,y]);add([-y,x])
    pins=[X[i][x] for i,x in enumerate(root)] if kind=='plant' else []
    if pins:pins.extend(84+i if F[i] else -84-i for i in A)
    s.conf_budget(20000)
    ok=s.solve_limited(assumptions=pins)
    out=dict(job=job,status=str(ok),stats=s.accum_stats())
    if pins:assert ok
    if ok:
        model=set(s.get_model())
        root=[next(c for c,x in enumerate(r) if x in model) for r in X]
        F=[int(i+84 in model) for i in range(83)]
        H=[i for i in A if i+1 in model]
        assert len(set(root))==83 and all((A,B)[F[h]][h] not in H for h in H)
        M={}
        for k,row in R.items():
            state=root[:]
            for t,c in enumerate(row):
                h=M[k,t]=state.index(c);assert h in H;old=state[:]
                for i,j in enumerate((A,B)[F[h]]):state[j]=old[i]
        assert all(M[u]==M[v] for u,v in E)
        out.update(key=[root,H,F],keyhash=sha(bytes(root+[255]+H+[255]+F)))
    s.delete()
    return out
if __name__=='__main__':
    out=dict(hashes={x.name:sha(x.read_bytes()) for x in [P,C,P.with_name('fresh_clock.py')]},cap=20000,coordinates='raw zero-based header inclusive [start,end), all nine. Job=start,sign,kind,g',results=[])
    with ProcessPoolExecutor(4) as pool:
        for kind in ('plant','target','control','free'):
            for r in pool.map(trial,itertools.product([0,1],[-1,1],[kind],[(0,1,2)] if kind=='free' else [(0,1,3),(0,3,7),(0,11,30),(0,27,55)])):
                print(r['job'],r['status'],r['stats'],flush=True)
                out['results'].append(r)
                P.with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')



