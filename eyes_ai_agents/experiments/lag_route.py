from branch_min import *
from functools import lru_cache
from math import comb
from collections import Counter
file=Path(__file__)
def ok(h):
    return not any((x+1)%83 in h for x in h)
def patterns():
    assert D['W1'][1:25]==D['E2'][1:25] and D['E2'][27]==D['W1'][28]==52
    for a,b,c in [('E2','W2',69),('W1','E3',29)]:
        assert D[a][1:3]==D[b][1:3] and D[a][3]!=D[b][3]
        assert [i for i in range(1,26)if D[a][i]==c]==([25] if c==69 else [7,21,25])
        assert D[b].index(c,1)==(6 if c==69 else 8)
    assert D['W1'][6]==D['E3'][4]==75
    yield {0,2,64}
    yield {0,2,62}
    for path in ([25],[21,25],[7,25],[7,21,25]):
        for j in (3,5):
            if path[0]==7 and j==5:continue
            h={0,3,8-j,83+j-path[0]}
            for i,t in zip([7,21], [next(x for x in path if x>=i)for i in [7,21]]):
                h.add((i-t)%83)
            for u,v in zip(path,path[1:]):h.add(83+u-v)
            if ok(h):yield h

def count(k,patterns,n=83):
    masks=[sum(1<<j for j,h in enumerate(patterns)if i in h)for i in range(n)]
    @lru_cache(None)
    def rec(p,r,odd,m):
        if not r:
            for x in range(p+1,n):m &= ~masks[x]
            dense=odd+(n-p)%2<=3
            return (1,int(dense),int(not m),int(dense or not m))
        total=[0]*4
        m &= ~masks[p+1]
        for x in range(p+2,n-2*r+1):
            a=rec(x,r-1,min(4,odd+(x-p)%2),m)
            for i,v in enumerate(a):total[i]+=v
            m &= ~masks[x]
        return tuple(total)
    return rec(0,k-1,0,(1<<len(patterns))-1)

def check():
    for k in range(2,7):
        a=[{0,2,6},{0,3,8},{0,3,7,9}]
        b=[0]*4
        for q in itertools.combinations(range(2,14),k-1):
            h=(0,)+q
            if any(y-x<2 for x,y in zip(h,h[1:])):continue
            d=sum((y-x)%2 for x,y in zip(h,h[1:]+(15,)))<=3
            fail=not any(p.issubset(h) for p in a)
            for i,v in enumerate([1,d,fail,d or fail]):b[i]+=v
        assert tuple(b)==count(k,a,15)
    # Independent forward single-card paths. Before the final trigger,
    # an unobserved victim goes to zero and cannot return in time.
    for seen in ([7,21],[]):
        states=[(x,{0,3 if seen else 2},x)for x in range(83)]
        for t in range(1,25):
            nxt=[]
            for x,h,start in states:
                choices=[x]
                if t in seen:
                    h=h|{x}
                    if x==0:choices=range(83)
                elif t>1:choices=[x,0]
                for y in choices:
                    g=h|{y} if t in seen else h
                    if ok(g):nxt.append(((y+1)%83,g,start))
            states=[v for v in nxt if v[0]==0 or v[0]+24-t+1>=83]
        assert {x for p,h,x in states if p==0}==({77,63,59} if seen else {59})

if __name__=='__main__':
    check()
    a=list(patterns())
    print(a)
    totals=count(37,a)
    assert totals[:2]==(comb(45,36),74391460)
    print(totals)
    cubes=file.with_name('lag_cube.json')
    z=json.loads(cubes.read_bytes())
    assert len(set(tuple(g)for g,s in z))==len(z)==1024
    for g,s in z:
        assert len(g)==10 and set(g)<={2,3}
        if s=='False':
            assert g.count(3)>=9
            if g.count(3)==9:
                h=set(itertools.accumulate(g+[2]*26,initial=0))
                print('cube',g,any(p<=h for p in a))
    files=[file,C,cubes]+[file.with_name(x+'.py')for x in ('lag_cube','lag_dense','branch_phase','branch_min')]
    result=dict(coordinates='raw zero-based header-inclusive [1,29)',patterns=list(map(sorted,a)),total_dense_route_union=totals,pilot=dict(Counter(s for g,s in z)),hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files})
    file.with_suffix('.json').write_text(json.dumps(result,indent=2))
