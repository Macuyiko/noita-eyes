from column_orbit import *
from math import gcd
Q=Path(__file__)
def layout(dat,selected=cols):
    rows=[{} for _ in range(2)]
    for i in selected:
        for j,c in enumerate(dat[i]):rows[j%2].setdefault(c,[]).append((i,off[j]))
    return rows
def parts(rows,common):
    adj={i:[] for d in rows for v in d.values() for i,t in v}
    for l in list(rows[0].values())+list(rows[1].values())+[rows[0][c]+rows[1][c] for c in common]:
        i,t=l[0]
        for j,u in l[1:]:
            adj[i].append((j,t-u));adj[j].append((i,u-t))
    groups=[];seen=set()
    for i in adj:
        if i in seen:continue
        pos={i:0};q=[i];g=0
        for x in q:
            for y,v in adj[x]:
                if y in pos:g=gcd(g,pos[x]+v-pos[y])
                else:pos[y]=pos[x]+v;q.append(y)
        seen.update(q)
        side=[{c:pos[i]+t for c,l in d.items() for i,t in l[:1] if i in pos} for d in rows]
        if any(len(set(x.values()))<len(x) for x in side):return
        if g and any(len({v%g for v in x.values()})<len(x) for x in side):return
        groups.append((pos,g,side))
    return groups
def lower(dat):
    rows=layout(dat)
    common=sorted(set(rows[0])&set(rows[1]))
    best=999;sets=[];count=0
    for m in range(1<<len(common)):
        fixed={c for i,c in enumerate(common) if m>>i&1}
        groups=parts(rows,fixed)
        if not groups:continue
        count+=1
        lost=set(common)-fixed
        for p,g,(a,b) in groups:
            for x,h in a.items():
                for y,k in b.items():
                    if x!=y and (h==k or g and (h-k)%g==0):lost.update([x,y])
        if lost&fixed:continue
        if len(lost)<best:best=len(lost);sets=[]
        if len(lost)==best:sets.append((sorted(fixed),sorted(lost)))
    return best,sets,count
if __name__=='__main__':
    print(lower(data))
