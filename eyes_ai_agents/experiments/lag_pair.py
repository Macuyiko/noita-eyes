from branch_phase import *
import random
F=Path(__file__)
old=json.loads(F.with_name('rotation_common_compare.json').read_text())
N=83
def group(nodes,edges):
    g={v:{v} for v in nodes}
    for a,b in edges:
        z=g[a]|g[b]
        for x in z:g[x]=z
    return {v:min(s)for v,s in g.items()}
def step(v,i=1):return (v[0],v[1]+i)
def pairs(rows):
    for k,r in rows.items():
        for i in range(1,len(r)):yield (k,i)
def make(rows):
    nodes=list(pairs(rows));tie=[];start=[]
    for k,i,l,j,n in windows.values():
        for z in range(n):tie.append(((k,i+z),(l,j+z)))
    for k,l in itertools.combinations(rows,2):
        for i in range(1,min(len(rows[k]),len(rows[l]))):
            start.append(((k,i),(l,i)))
            if rows[k][i]!=rows[l][i]:break
            tie.append(((k,i),(l,i)))
    g=group(nodes,tie)
    big={v:(g.get(step(v,-1)),g[v]) for v in nodes}
    P=defaultdict(list)
    for x,y in big.items():P[y].append(x)
    return g,P,start
def charts(rows):
    z={}
    for k,r in rows.items():
        d=old['key']['deck'][:]
        for i,h in enumerate(old['inputs'][k]):
            z[k,i]=d
            d=[d[j]for j in old['key']['rows'][h]]
    return z
def lattice(rows):
    g,P,start=make(rows)
    z=charts(rows);nodes=list(pairs(rows))+[(k,len(r)+j)for k,r in rows.items()for j in range(2)]
    links=defaultdict(list)
    def edge(a,b,M):
        links[a].append((b,M));links[b].append((a,[M.index(i)for i in range(N)]))
    I=list(range(N))
    for a,b in start:
        for i in range(2):edge(step(a,i),step(b,i),I)
    for p,r in P.items():
        for a,b in zip(r,r[1:]):
            if a[1]==b[1] and (a,b)in start:continue
            M=[z[b][z[a].index(c)]for c in range(N)]
            for i in range(3):edge(step(a,i),step(b,i),M)
    maps={};root={};groups={}
    for v in nodes:
        if v in maps:continue
        maps[v]=I;root[v]=v;q=[v]
        for x in q:
            for y,M in links[x]:
                R=[M[i]for i in maps[x]]
                if y in maps:
                    if R!=maps[y]:raise ValueError((x,y))
                else:root[y]=v;maps[y]=R;q.append(y)
        groups[v]=q
    return g,P,maps,root,groups
if __name__=='__main__':
    g,P,maps,root,groups=lattice(D)
    print(len(set(g.values())),len(P),len(groups),Counter(map(len,groups.values())))
    for a,q in groups.items():
        if len(q)<2:continue
        v=[(g[k,t],maps[k,t].index(D[k][t]))for k,t in q if (k,t)in g]
        if len(set(v))!=len(set(h for h,x in v))or len(set(v))!=len(set(x for h,x in v)):print('conflict',q,v)
