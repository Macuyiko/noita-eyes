from shuffle_tree import *
from collections import Counter
where={'E2':25,'W4':21}
def frame(k,i):
    return k if i>where.get(k,1000) else 'root'
def equations(data):
    for name,(a,i,b,j,n) in windows.items():
        for t in range(int(name=='W1S'),n):
            yield (frame(a,i+t),data[a][i+t]),(frame(b,j+t),data[b][j+t]),j-i
    for k,i in where.items():yield ('root',data[k][i]),('zero',0),-i
def groups_for(eq):
    adj=defaultdict(list)
    for a,b,d in eq:
        adj[a].append((b,d));adj[b].append((a,-d))
    for k in ['root',*where]:
        for c in range(83):adj[k,c]
    done=set()
    for x in adj:
        if x in done:continue
        r={x:0};q=[x]
        for j in q:
            for y,d in adj[j]:
                if y not in r:r[y]=(r[j]+d)%83;q.append(y)
                else:assert r[y]==(r[j]+d)%83
        done.update(q)
        yield r
if __name__=='__main__':
    groups=list(groups_for(equations(data)))
    print(Counter(map(len,groups)))
    for g in groups:
        if len(g)>5:print(len(g),Counter(k for k,c in g))
