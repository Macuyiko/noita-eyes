from fresh_clock import *
Q=Path(__file__)
def groups(data,h,edges,n=83):
    adj=defaultdict(list)
    for g in components(edges):
        first=[(data[k][t],t) for k,t in g if data[k].index(data[k][t],h)==t]
        for (x,i),(y,j) in itertools.combinations(first,2):
            adj[x].append((y,i,j));adj[y].append((x,j,i))
    left=set(range(n));out=[]
    while left:
        u=min(left);p={u:(0,)*6};q=[u]
        for x in q:
            for y,i,j in adj[x]:
                a=list(p[x]);a[0]+=j-i;a[1+i%5]-=1;a[1+j%5]+=1
                if y not in p:p[y]=tuple(a);q.append(y)
                else:assert p[y]==tuple(a),(p[y],a)
        left-=set(q)
        signals=set()
        for x in p:
            for row in data.values():
                if x not in row[h:]:continue
                t=row.index(x,h)
                a=list(p[x]);a[0]-=t;a[1+t%5]-=1
                signals.add(tuple(a))
        out.append((p,sorted(signals)))
    return sorted(out,key=lambda item:len(item[1]),reverse=True)
def policies(data):
    edges=ties(data)
    return [[e for e in edges if e[:2]!=(('W1',64),('W1',94))],[e for e in edges if e[-1]]]
if __name__=='__main__':
    data=json.loads(C.read_bytes())['full']
    for h in (0,1):
        for edges in policies(data):
            for p,s in groups(data,h,edges)[:6]:
                print(h,len(edges),list(p),len(s),len(set(k[1:] for k in s)))
