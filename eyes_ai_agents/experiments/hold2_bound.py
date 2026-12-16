from hold2_sched import *
import igraph as ig
from functools import lru_cache
src=Path(__file__)
pairs=[tuple(p)for p in json.loads(src.with_name('hold2_pack.json').read_bytes())['pairs']if p!=[1,42]]
def uf(rows,extra):
    parents={}
    def root(x):
        if x not in parents:parents[x]=x
        if parents[x]!=x:parents[x]=root(parents[x])
        return parents[x]
    def join(a,b):parents[root(a)]=root(b)
    paths={}
    for k,r in rows.items():
        for i in range(1,len(r)):
            join((k,i),paths.setdefault(tuple(r[1:i+1]),(k,i)))
    for a,b in ties:join(a,b)
    if extra:
        for i in (43,46,49):
            for x in col(i):join(col(i)[0],x)
    P={}
    for k,r in rows.items():
        cur=Counter()
        for i in range(1,len(r)):
            P[k,i]=cur.copy();cur[root((k,i))]+=1
    return P
def sub(x,y):
    z=x.copy();z.subtract(y);return Counter({k:v for k,v in z.items()if v})
def features(rows,extra):
    T=trace(rows)
    P=uf(rows,extra)
    groups=defaultdict(list)
    for a,b in ties+([(col(43)[0],y)for y in col(43)[1:]]if extra else []):
        groups[T[a]].append((T[b],sub(P[b],P[a])))
        groups[T[b]].append((T[a],sub(P[a],P[b])))
    components=[];pot={}
    for x in sorted(set(T.values())):
        if x in pot:continue
        nodes=[x];pot[x]=Counter()
        for y in nodes:
            for z,c in groups[y]:
                if z not in pot:
                    nodes.append(z);pot[z]=pot[y].copy();pot[z].update(c)
        entries=[a for a,t in T.items()if t in nodes]
        E=[sub(pot[T[a]],P[a])for a in entries]
        buckets=defaultdict(list)
        for i,j in itertools.combinations(range(len(E)),2):
            c=sub(E[i],E[j])
            lo=sum(v for v in c.values()if v<0)
            hi=sum(v for v in c.values()if v>0)
            buckets[lo,hi].append((i,j))
        components.append((nodes,entries,[sum(e.values())%2 for e in E],buckets))
    return components
@lru_cache(None)
def edge(a,b,lo,hi):
    return not any((a*(lo+hi)+(b-a)*t)%82==0 for t in range(lo,hi+1))
def clique(n,edges):
    if not n:return []
    if not edges:return [0]
    g=ig.Graph(n,edges)
    # use complement independent set or exact clique
    return list(g.largest_cliques()[0])
def solve(par,cs):
    a,b=par
    rows=[]
    for nodes,entries,parities,buckets in cs:
        edges=[e for (lo,hi),v in buckets.items()if edge(a,b,lo,hi) for e in v]
        if (b-a)%2:
            q=clique(len(entries),edges)
            rows.append([len(nodes),[entries[i]for i in q],[]])
        else:
            row=[len(nodes)]
            for j in (0,1):
                ix=[i for i,h in enumerate(parities)if a*h%2==j]
                idx={v:i for i,v in enumerate(ix)}
                ee=[(idx[u],idx[v])for u,v in edges if u in idx and v in idx]
                row.append([entries[ix[i]] for i in clique(len(ix),ee)])
            rows.append(row)
    if (b-a)%2:k=max(len(r[1])for r in rows)
    else:
        feasible={(0,0,0)}
        for w,x,y in rows:
            feasible={(m+l,max(p,i),max(q,j))for m,p,q in feasible for l,i,j in [(w if a%2==0 else 0,len(x),len(y)),(0,len(y),len(x))]if m+l<=41}
        k=min(p+q for m,p,q in feasible if m==41 or a%2)
    return dict(pair=par,K=k,rows=rows)
if __name__=='__main__':
    cs=features(D,True);print('features',len(cs),flush=True)
    data=[]
    for p in pairs:
        r=solve(p,cs);data.append(r)
        print(p,r['K'],flush=True)
    src.with_suffix('.json').write_text(json.dumps(data))
