from hold2_walk import *
from collections import defaultdict
def groups(T,ties,odd):
    g=defaultdict(list)
    for u,v in ties:
        x,y=T[u],T[v]
        for j,k in [(x,y),(y,x)]:g[j].append((k,odd*((u[1]^v[1])&1)))
    seen={};out=[]
    for x in set(T.values()):
        if x in seen:continue
        L=[x];seen[x]=0
        for y in L:
            for z,c in g[y]:
                if z not in seen:L.append(z);seen[z]=seen[y]^c
                assert seen[z]==seen[y]^c
        out.append(([z for z in L if not seen[z]],[z for z in L if seen[z]]))
    return sorted(out,key=lambda r:-sum(map(len,r)))
def build(T,ties,a):
    # For every possible slot parity collect reads requiring a small-side head.
    occ=defaultdict(list)
    for (k,i),x in T.items():occ[x,a*i%2,k].append(i-2)
    tests={}
    for x in set(T.values()):
        for p in (0,1):
            t=set()
            for k in D:
                seq=sorted(occ[x,p,k])
                t.update(j-i for i,j in zip(seq,seq[1:]) if j-i<40)
            tests[x,p]=t
    G=[]
    for x,y in groups(T,ties,a%2):
        G.append([(len(l),set().union(*(tests[z,0] for z in l),*(tests[z,1] for z in r))) for l,r in [(x,y),(y,x)]])
    return G
def solver(a,G):
    M=(1<<41)-1
    def rot(h,r):
        r%=41
        return (h<<r&M)|(h>>(41-r))
    masks=[sum(1<<((a*i+2*j)%41) for j in range(i+1))for i in range(40)]
    rules=[[(w,[masks[i] for i in sorted(t)])for w,t in row]for row in G]
    def check(h):
        H=sum(1<<x for x in h);d=0
        for v in h:d|=rot(H,-v)
        dp=1
        for row in rules:
            q=0
            for w,t in row:
                if all(d&v for v in t):q|=dp<<w
            dp=q
            if not dp:return False
        return bool(dp>>41&1)
    return check
if __name__=='__main__':
    for a,b in pairs:
        if b-a!=2:continue
        f=solver(a,build(T,ties,a))
        for k in range(1,8):
            h=next((v for v in itertools.combinations(range(1,41),k-1)if f((0,)+v)),None)
            if h is not None:break
        print(a,k,h,flush=True)
