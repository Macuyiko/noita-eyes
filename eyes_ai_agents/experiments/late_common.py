from late_full import *
def preliminary(events,start):
    edges=base+[(g[0],x) for i,g in cells.items() for x in g[1:]]
    eq=defaultdict(list);obs={};head=defaultdict(list)
    for k,row in R.items():
        a=0
        for i,c in enumerate(row):
            if i<start:continue
            x=k if a else 'root',a,c
            obs[k,i]=x,i-a
            head[x].append((i-a,(k,i) in events))
            eq[x]
            if (k,i) in events:a=i+1
    for u,v in edges:
        x,i=obs[u];y,j=obs[v]
        eq[x].append((y,j-i));eq[y].append((x,i-j))
    seen=set()
    for x in eq:
        if x in seen:continue
        pos={x:0};q=[x]
        for y in q:
            for z,d in eq[y]:
                h=(pos[y]+d)%83
                if z not in pos:pos[z]=h;q.append(z)
                if pos[z]!=h:return False
        seen.update(q)
        if len(set((k,a,p) for (k,a,c),p in pos.items()))<len(pos):return False
        hh=[((pos[y]-i)%83,b) for y in q for i,b in head[y]]
        if any(b for _,b in hh):
            a=next(v for v,b in hh if b)
            if any((v==a)!=b for v,b in hh):return False
        H=set(v for v,b in hh)
        if any((v-1)%83 in H for v,b in hh if not b):return False
    return True

def candidates(start):
    early=[(k,i) for k in R for i in ([0,25,26,27] if not start else [25,26,27])]
    late=[('W1',i) for i in [*range(59,69),*range(89,99)]]
    allcells=[(k,i) for k in R for i in range(start,len(R[k]))]
    seen=set()
    for x,y,z in itertools.product(early,late,allcells):
        items=tuple(sorted({x,y,z}))
        if len(items)!=3 or items in seen:continue
        seen.add(items)
        yield items
if __name__=='__main__':
    for s in (0,1):
        pool=list(candidates(s))
        yes=[p for p in pool if preliminary(p,s)]
        print(s,len(pool),len(yes),yes[:5],flush=True)
