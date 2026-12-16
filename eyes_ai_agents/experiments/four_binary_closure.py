from four_binary_reason import *
def closure(f,ids):
    gr=defaultdict(list)
    for (k,t),h in ids.items():
        h='trig' if (k,t) in f else h
        key=(k,sum(u<t for a,u in f if a==k),data[k][t])
        gr[h].append((key,t));gr[key].append((h,-t))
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
                if pos[u]==pos[v] and 'trig' in (u,v):return ['trigger',u,v]
                if (pos[u]-pos[v])%83==1 and u!='trig' or (pos[v]-pos[u])%83==1 and v!='trig':return ['adj',u,v]
if __name__=='__main__':
 for e,b in enumerate_cases(data):
    if sum(map(sum,b.values()))<=3 and (item:=layout(data,e,b)):
        print(e,sorted(item[0]),closure(*item))
