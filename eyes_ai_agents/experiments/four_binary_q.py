from four_binary_reason import *
def closure(f,ids):
    gr=defaultdict(list)
    for (k,t),h in ids.items():
        h='trig' if (k,t) in f else h
        key=(k,sum(u<t for a,u in f if a==k),data[k][t])
        gr[h].append((key,t));gr[key].append((h,-t))
    for k,t in f:
        for i in range(t+1,120):
            if (k,i) not in ids:break
            if data[k][i]==data[k][t]:
                h='trig' if (k,i) in f else ids[k,i]
                gr['q'].append((h,1-(i-t)));gr[h].append(('q',i-t-1))
            if (k,i) in f:break
    seen=set()
    for x in gr:
        if x in seen:continue
        pos={x:0};q=[x]
        for u in q:
            for v,w in gr[u]:
                z=(pos[u]+w)%83
                if v not in pos:pos[v]=z;q.append(v)
                if z!=pos[v]:return ['cycle']
        seen.update(pos)
        for u,v in combinations(pos,2):
            if isinstance(u,tuple) and isinstance(v,tuple):
                if u[:2]==v[:2] and pos[u]==pos[v]:return ['same',u,v]
            elif not isinstance(u,tuple) and not isinstance(v,tuple):
                if pos[u]==pos[v] and ('trig' in (u,v) or 'q' in (u,v)):return ['trigger',u,v]
                if 'q' in (u,v):continue
                if (pos[u]-pos[v])%83==1 and u!='trig' or (pos[v]-pos[u])%83==1 and v!='trig':return ['adj',u,v]
from four_binary_fork import cases
def expand(e,b,j):
    f,ids=layout(data,e,b)
    f=f|{('W1',30+j),('E2',35+j)}
    ids=ids|{(k,start+i):999+i for k,start in [('W1',30),('E2',35)] for i in [0,1]}
    return f,ids
if __name__=='__main__':
    for e,b,j in cases():
        f,ids=expand(e,b,j)
        ids.update({('W1',96):2000,('E2',106):2001})
        print(e,j,[closure(f|set(v),ids) for v in [[],[('W1',96)],[('E2',106)],[('W1',96),('E2',106)]]])
