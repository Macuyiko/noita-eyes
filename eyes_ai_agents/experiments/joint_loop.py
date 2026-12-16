from fresh_clock import C,ties,components
from three_cycle_saturated import expand
from pathlib import Path
import json,hashlib,random,itertools
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Cadical195
from pysat.card import CardEnc
P=Path(__file__)
L=P.with_name('four_card_loop.json')
pool=json.loads(L.read_bytes())
D=json.loads(C.read_bytes())['full']
edges=[(u,v) for u,v,_,b in ties(D) if b]
def sha(x):return hashlib.sha256(x).hexdigest()
def trial(job):
    start,idx,kind,cap,*extra=job
    rng=random.Random(2169+start+idx*5)
    A,B=expand(*pool['gs'][idx])
    R={k:r[start:] for k,r in D.items()}
    T=[40,21,26,67]
    E=[((k,t-start),(l,u-start)) for (k,t),(l,u) in edges]
    if kind=='control':
        def f(t):return t if t<49 or t>=97 else 49+(t-49+32)%48
        R={k:[r[f(i)] for i in range(start,len(r))] for k,r in D.items()}
        E=[((k,f(f(t))-start),(l,f(f(u))-start)) for (k,t),(l,u) in edges]
        assert all(R[x][a]==D[k][t] and R[y][b]==D[l][u] for ((x,a),(y,b)),((k,t),(l,u)) in zip(E,edges))
    if kind=='local':
        anchors=set(sum(([u,v] for u,v in edges),[]))
        rnd=random.Random(2170+extra[0])
        for k,r in D.items():
            pos=[i for i in range(49,len(r)) if (k,i) not in anchors]
            vals=[r[i] for i in pos]
            x=r[:]
            while True:
                rnd.shuffle(vals)
                for i,c in zip(pos,vals):x[i]=c
                if all(a!=b for a,b in zip(x,x[1:])):break
            R[k]=x[start:]
    if len(extra)>1:T=extra[1]
    plant=None
    if kind=='plant':
        root=rng.sample(range(83),83)
        H=rng.sample([h for h in range(1,82,2) if A[h]==B[h]],37)
        F=[rng.randrange(2) for _ in A]
        M={(k,i):rng.choice(H) for k,r in R.items() for i in range(len(r))}
        for group in components(E):
            for u in group:M[u]=M[group[0]]
        for k,r in R.items():
            state=root[:]
            for t in range(len(r)):
                h=M[k,t];r[t]=state[h];old=state[:]
                for i,j in enumerate((A,B)[F[h]]):state[j]=old[i]
        plant=sha(bytes(root+[255]+H+[255]+F))
        T=[c for c,n in Counter(R[k][i] for pair in E for k,i in pair).most_common(4)]
    s=Cadical195();add=s.add_clause
    top=166
    def var():
        nonlocal top
        top+=1
        return top
    X={}
    for c in T:
        X[c]=[var() for i in A]
        add(X[c])
        enc=CardEnc.atmost(X[c],1,top_id=top)
        top=enc.nv;s.append_formula(enc.clauses)
    for i in A:
        for x,y in itertools.combinations(T,2):add([-X[x][i],-X[y][i]])
        add([-1-i,84+i,-1-A[i]])
        add([-1-i,-84-i,-1-B[i]])
    states={():list(range(83))};src={};memo={};obs={};bits={};branch={}
    def at(j,c):
        if j<83:return X[c][j]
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
            if c in T:opts=obs[k,t]=[at(j,c) for j in st]
            if key in states:
                bits[k,t]=branch[key];continue
            bits[k,t]=branch[key]=v=var()
            if c in T:
                add(opts)
                for h,x in enumerate(opts):
                    add([-x,h+1]);add([-x,84+h,-v]);add([-x,-84-h,v])
            new=[None]*83
            for i,h in enumerate(A):
                if A[i]==B[i]:new[h]=st[i]
                else:
                    j=83+len(src);src[j]=v,st[i],st[B.index(h)];new[h]=j
            states[key]=new
    for u,v in E:
        add([-bits[u],bits[v]]);add([-bits[v],bits[u]])
    equal=[]
    for group in components(E):
        group=[u for u in group if u in obs]
        for u,v in zip(group,group[1:]):
            equal.append((u,v))
            for x,y in zip(obs[u],obs[v]):add([-x,y]);add([-y,x])
    s.conf_budget(cap)
    ok=s.solve_limited()
    out=dict(job=job,status=str(ok),stats=s.accum_stats(),plant=plant,cards=T,equal=len(equal))
    if plant:assert ok!=False
    if ok:
        model=set(s.get_model())
        root={c:next(i for i,v in enumerate(X[c]) if v in model) for c in T}
        F=[int(i+84 in model) for i in range(83)]
        H=[i for i in A if i+1 in model]
        assert len(set(root.values()))==len(T) and all((A,B)[F[h]][h] not in H for h in H)
        M={};U={};check={}
        for k,row in R.items():
            state=root.copy()
            for t,c in enumerate(row):
                v=U[k,t]=int(bits[k,t] in model)
                assert check.setdefault(tuple(row[:t+1]),v)==v
                if c in T:
                    h=M[k,t]=state[c];assert h in H and F[h]==v
                for d in T:state[d]=(A,B)[v][state[d]]
        assert all(M[u]==M[v] for u,v in equal) and all(U[u]==U[v] for u,v in E)
        key=[root,H,F,list(U.values())]
        out.update(key=key,keyhash=sha(json.dumps(key).encode()))
    s.delete()
    return out
def run(path,jobs):
    out=dict(hashes={x.name:sha(x.read_bytes()) for x in [P,path,C,L,P.with_name('fresh_clock.py'),P.with_name('seeded_row_pair_classes.py')]},coordinates='raw zero-based header inclusive [start,end), all nine. Job=start,index into four_card_loop.json,kind,cap',results=[])
    with ProcessPoolExecutor(8) as poolx:
        for i,r in enumerate(poolx.map(trial,jobs)):
            out['results'].append(r)
            if i%24==23:print(i+1,Counter((x['job'][2],x['status']) for x in out['results']),flush=True)
    path.with_suffix('.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':
    ids=random.Random(2169).sample([i for i,t in enumerate(pool['counts'][1]) if t],24)
    run(P,[(s,i,k,5000) for k in ('plant','target','control') for s in (0,1) for i in ids])


