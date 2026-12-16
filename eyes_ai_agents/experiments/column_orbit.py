from fresh_clock import C,ties
from pathlib import Path
import itertools,random,json,hashlib
from collections import Counter
P=Path(__file__)
D=json.loads(C.read_bytes())['full']
cols=list(range(32,57))
off=(0,1,6,8)
cells={i:[('W1',i),('E2',i+5),('W1',i+30),('E2',i+40)] for i in cols}
def get(u):return D[u[0]][u[1]]
data={i:tuple(map(get,cells[i])) for i in cols}
fixed=[(u,v,(v[1]-u[1])//5) for u,v,_,r in ties(D) if r and (v[1]-u[1])%5==0]
base=[(get(u),get(v),d) for u,v,d in fixed]
anch={q for u,v,d in fixed for q in (u,v)}
test=[i for i in cols if not set(cells[i])&anch]
full=[i for i in cols if all(u in anch for u in cells[i])]
optional=[i for i in cols if i not in full]
def add(state,eq):
    out=state.copy()
    for x,y,d in eq:
        g,a=out.get(x,({x:0},0))
        h,b=out.get(y,({y:0},0))
        if g is h:
            if (b-a-d)%83:return
            continue
        moved={j:(t+a+d-b)%83 for j,t in h.items()}
        if not set(g.values()).isdisjoint(moved.values()):return
        M={**g,**moved}
        for j,t in M.items():out[j]=(M,t)
    return out
def col(row):return [(row[0],x,d) for x,d in zip(row[1:],off[1:])]
def fit(dat,eq=base,check=False):
    start=add({},eq)
    assert start is not None
    for i in full:
        assert all(start[x][0] is start[y][0] and (start[y][1]-start[x][1]-d)%83==0 for x,y,d in col(dat[i]))
    best={i:[-1,[]] for i in test+[None]}
    def rec(k,st,used):
        if len(used)+len(optional)-k<min(z[0] for z in best.values()):return
        if k==len(optional):
            for i,z in best.items():
                if i in used or z[0]>len(used):continue
                if len(used)>z[0]:z[:]=[len(used),[]]
                z[1].append((used,st))
            return
        i=optional[k]
        other=add(st,col(dat[i]))
        if other is not None:rec(k+1,other,used+[i])
        rec(k+1,st,used)
    rec(0,start,[])
    calls=[];veto=[];keys={}
    if check:
        for n,fits in best.values():
            for u,st in fits:
                name=','.join(map(str,u))
                if name in keys:continue
                deck=pack(st)
                assert all((deck.index(y)-deck.index(x)-d)%83==0 for x,y,d in eq+sum((col(dat[i]) for i in u+full),[]))
                keys[name]=deck
    for i in test:
        fits=best[i][1]
        if all(add(st,col(dat[i])) is None for u,st in fits):veto.append(i)
        for a,b in itertools.permutations(range(4),2):
            x=dat[i][a];d=off[b]-off[a]
            votes=set()
            for u,st in fits:
                g,z=st.get(x,({},0))
                votes.add(next((j for j,t in g.items() if (t-z-d)%83==0),None))
            if len(votes)==1 and None not in votes:
                calls.append((i,a,b,votes.pop(),dat[i][b]))
    return dict(keys=keys,maximum=len(full)+best[None][0],optima=[x for x,s in best[None][1]],calls=calls,veto=veto)

def pack(st):
    groups=sorted([g for x,(g,t) in st.items() if x==min(g)],key=len,reverse=True)
    deck=[None]*83
    def fill(i):
        if i==len(groups):return True
        g=groups[i]
        for j in range(83 if i else 1):
            pairs=[((j+t)%83,x) for x,t in g.items()]
            if any(deck[h]!=None for h,x in pairs):continue
            for h,x in pairs:deck[h]=x
            if fill(i+1):return True
            for h,x in pairs:deck[h]=None
        return False
    assert fill(0)
    left=iter(sorted(set(range(83))-set(deck)))
    return [next(left) if x==None else x for x in deck]
def plant(rng):
    deck=rng.sample(range(83),83)
    m={}
    for i in cols:
        for j,u in enumerate(cells[i]):m[u]=deck[(i+off[j])%83]
    eq=[]
    for u,v,d in fixed:
        if u not in m and v not in m:m[u]=rng.choice(deck)
        if u not in m:m[u]=deck[(deck.index(m[v])-d)%83]
        if v not in m:m[v]=deck[(deck.index(m[u])+d)%83]
        assert (deck.index(m[v])-deck.index(m[u]))%83==d
        eq.append((m[u],m[v],d))
    dat={i:tuple(m[u] for u in cells[i]) for i in cols}
    r=fit(dat,eq)
    assert r['maximum']==25 and len(r['calls'])>0 and all(x==y for i,a,b,x,y in r['calls'])
    return sha(bytes(deck)),len(r['calls'])
def sha(x):return hashlib.sha256(x).hexdigest()
def control(rng):
    while True:
        dat=dict(data)
        for j in range(4):
            q=rng.sample(test,len(test))
            for i,k in zip(test,q):
                r=list(dat[i]);r[j]=data[k][j];dat[i]=tuple(r)
        if any(dat[i][j]==dat[i+1][j] for i in cols[:-1] for j in range(4)):continue
        if any(dat[i][j]==D[k][t+(1 if i==56 else -1)] for i in (32,56) for j,(k,t) in enumerate(cells[i])):continue
        shuffled={k:r[:] for k,r in D.items()}
        for i in test:
            for (k,t),x in zip(cells[i],dat[i]):shuffled[k][t]=x
        if [(u,v) for u,v,_,b in ties(shuffled) if b]!=[(u,v) for u,v,_,b in ties(D) if b]:continue
        if any(any(tuple(dat[i][j] for j in pair)==tuple(dat[k][j] for j in pair) for i in test for k in cols if i!=k) for pair in [(0,1),(0,2),(1,3),(2,3)]):continue
        r=fit(dat)
        return r['maximum'],len(r['calls']),sum(x==y for i,a,b,x,y in r['calls'])
if __name__=='__main__':
    rng=random.Random(2171)
    r=fit(data,check=True)
    print(len(r['keys']),r['calls'],flush=True)
    plants=[plant(rng) for _ in range(16)]
    print(plants[0],flush=True)
    ctrl=[control(rng) for _ in range(99)]
    print(Counter(x for x,y,z in ctrl),Counter(z for x,y,z in ctrl))
    out=dict(sha256={p.name:sha(p.read_bytes()) for p in (C,P,P.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive. W1 i, E2 i+5, W1 i+30, E2 i+40',fixed=fixed,columns=cols,test=test,full=full,target=r,keyhash={k:sha(bytes(v)) for k,v in r['keys'].items()},seed=2171,plants=plants,controls=ctrl)
    P.with_suffix('.json').write_text(json.dumps(out,indent=1)+'\n')

