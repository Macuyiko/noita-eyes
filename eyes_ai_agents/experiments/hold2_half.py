from hold2_sched import *
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
from concurrent.futures import ProcessPoolExecutor
file=Path(__file__)
def plant(seed):
    rng=random.Random(seed);d=rng.sample(range(83),83)
    heads=rng.sample(range(82),37);kind={h:rng.randrange(2) for h in heads}
    parent={}
    def r(a):
        if a not in parent:parent[a]=a
        if parent[a]!=a:parent[a]=r(parent[a])
        return parent[a]
    for a,b in ties:parent[r(a)]=r(b)
    rows={};tape={};memo={};first=rng.choice(heads)
    for k,row in D.items():
        out=[None];deck=d[:];ph=0
        for t in range(1,len(row)):
            h=first if t==1 else memo.setdefault(r((k,t)),rng.choice(heads))
            tape[k,t]=h;p=(h+ph)%82
            out.append(deck[p]);deck[p],deck[82]=deck[82],deck[p];ph=(ph+1+41*kind[h])%82
        rows[k]=out
    d[first],d[82]=d[82],d[first]
    return rows,(d,first,kind)
def components(T):
    g=defaultdict(list)
    for a,b in ties:
        x,y=T[a],T[b]
        g[x].append((y,b[1]-a[1]));g[y].append((x,a[1]-b[1]))
    p={};groups=[]
    for v in sorted(set(T.values())):
        if v in p:continue
        p[v]=0;q=[v]
        for x in q:
            for y,w in g[x]:
                if y not in p:p[y]=(p[x]+w)%41;q.append(y)
                assert p[y]==(p[x]+w)%41
        groups.append(q)
    groups.sort(key=len,reverse=True)
    return p,groups
def model(K,seed=None):
    rows,key=(D,None)if seed is None else plant(seed)
    T=trace(rows)
    p,groups=components(T)
    first=rows['W1'][1]
    pool=IDPool();v=pool.id;s=Solver(name='cadical195');add=s.add_clause
    def atmost(L,n):
        if len(L)>n:
            for clause in CardEnc.atmost(L,n,vpool=pool,encoding=1).clauses:add(clause)
    def xor(a,b,c):
        for i,j in itertools.product((1,-1),repeat=2):add([a*i,b*j,-c*i*j])
    # Each ring coordinate is uniquely identified by (residue mod 41, parity).
    X={x:v()for x in range(83) if x!=first}
    E=[[v(),v()]for _ in range(41)];B=[[v(),v()]for _ in range(41)]
    atmost(sum(E,[]),K)
    M=[[[]for _ in range(2)]for _ in range(41)]
    O={}
    for i,grp in enumerate(groups):
        offsets=range(41) if i or key else [0]
        if key:offsets=[key[0].index(grp[0])%41]
        options={o:v()for o in offsets}
        add(list(options.values()));atmost(list(options.values()),1)
        for x in grp:
            O[x]={(o+p[x])%41:z for o,z in options.items()}
            for u,z in O[x].items():
                for j in (0,1):
                    w=v();M[u][j].append(w)
                    add([-z,-X[x]if j else X[x],w])
    for m in M:
        for lst in m:atmost(lst,1)
    if key:
        d,h,kind=key
        for x in X:add([X[x] if d.index(x)%2 else -X[x]])
        for i,j in kind.items():add([B[i%41][i%2] if j else -B[i%41][i%2]])
    Y={};C0={};top=v()
    # phase at raw 2 has parity top. Any enabled input of the corresponding class can open.
    for j in (0,1):
        aux=[]
        for u in range(41):
            for m in (0,1):
                w=v();aux.append(w);add([-w,E[u][m]]);add([-w,B[u][m]if j else -B[u][m]])
        add(([top]if j else [-top])+aux)
    tree={}
    for k,r in rows.items():
        ph=top
        for t in range(2,len(r)):
            path=tuple(r[1:t+1])
            if path not in tree:
                x=T[k,t];y=v();c=v();n=v()
                xor(ph,X[x],y);xor(ph,c,-n)
                for pos,z in O[x].items():
                    u=(pos-t+1)%41
                    for j in (0,1):
                        cond=[-z,-y if j else y]
                        add(cond+[E[u][j]]);add(cond+[-c,B[u][j]]);add(cond+[c,-B[u][j]])
                tree[path]=(y,c,n)
            Y[k,t],C0[k,t],ph=tree[path]
    for a,b in ties:
        for arr in (Y,C0):
            add([-arr[a],arr[b]]);add([arr[a],-arr[b]])
    def get():
        m=set(s.get_model())
        def slot(u,j):return u if u%2==j else u+41
        d=[None]*83
        for x in X:
            u=next(u for u,z in O[x].items() if z in m)
            i=slot(u,int(X[x]in m))
            assert d[i]is None
            d[i]=x
        it=iter(sorted(set(range(83))-{first}-set(d)))
        for i in range(82):
            if d[i]is None:d[i]=next(it)
        kind={slot(u,j):int(B[u][j]in m)for u in range(41) for j in (0,1) if E[u][j]in m}
        h=next(h for h,z in kind.items() if z==int(top not in m))
        d[82],d[h]=d[h],first
        tape={}
        for k,r in rows.items():
            a=d[:];ph=0
            for t in range(1,len(r)):
                q=a.index(r[t]);assert q<82
                y=(q-ph)%82
                tape[k,t]=y;a[82],a[q]=a[q],a[82]
                ph=(ph+1+41*kind[y])%82
        assert all(tape[a]==tape[b]for a,b in ties)
        return d,kind
    return s,C0,get
def test(args):
    k,seed,cap=args
    s,_,get=model(k,seed)
    s.conf_budget(cap);q=s.solve_limited()
    item=[k,seed,str(q),s.accum_stats(),get() if q else None]
    print(item[:4],flush=True);s.delete()
    return item
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=6)as ex:
        out=list(ex.map(test,[(37,i,5000)for i in range(22490,22496)]))
        assert all(r[2]=='True'for r in out)
        out+=list(ex.map(test,[(k,None,30000)for k in [41,42,45,50,60,82]]))
    file.with_suffix('.json').write_text(json.dumps(out))
