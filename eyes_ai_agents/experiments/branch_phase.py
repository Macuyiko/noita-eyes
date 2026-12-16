from branch_min import *
from collections import defaultdict,Counter
Z=Path(__file__)
windows={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
def weak(d):
    out=[]
    for k,i,l,j,n in windows.values():
        sub=list(zip(d[k][i:i+n],d[l][j:j+n]))
        out.extend(((k,i+t),(l,j+t))for t,p in enumerate(sub)if sub.count(p)>1)
    return out
def parts(d,begin,events,ties):
    # Card phase at time zero within each uninterrupted use of A.
    adj=defaultdict(list);read=defaultdict(list)
    for k,b in begin.items():
        for i in range(b,len(d[k])):
            v=(k if i>events.get(k,999) else '*',d[k][i])
            adj[v];read[v].append((i,int(events.get(k)==i)))
    for (k,i),(l,j) in ties:
        if k not in begin or l not in begin:continue
        x=(k if i>events.get(k,999)else '*',d[k][i])
        y=(l if j>events.get(l,999)else '*',d[l][j])
        adj[x].append((y,i-j));adj[y].append((x,j-i))
    seen=set();out=[]
    for v in adj:
        if v in seen:continue
        phase={v:0};stack=[v];diff=[]
        while stack:
            x=stack.pop();seen.add(x)
            for y,h in adj[x]:
                z=phase[x]+h
                if y in phase:diff.append(z-phase[y])
                else:phase[y]=z;stack.append(y)
        items=[(g,c,z)for (g,c),z in phase.items()]
        heads=[(phase[x]+t,b) for x in phase for t,b in read[x]]
        ok=[]
        for n in range(1,84):
            if any(z%n for z in diff):continue
            if len({(g,z%n)for g,c,z in items})!=len(items):continue
            a={z%n for z,b in heads if not b};b={z%n for z,b in heads if b}
            if a&b or any((z+1)%n in a|b for z in a):continue
            ok.append(n)
        out.append((items,heads,ok))
    return out
def query(t,u,first=8):
    return parts(D,{k:first for k in ('E1','W1','E2')},{'W1':t,'E2':u},weak(D))
if __name__=='__main__':
    for t,u in itertools.product(range(60,67),range(25,28)):
        a=query(t,u)
        print(t,u,[(len(g),len(ok),ok[:2])for g,h,ok in a if len(g)>2 or not ok])
