from rotation_lower import *
from itertools import combinations_with_replacement
from bisect import bisect_right
p=Path(__file__)
data=json.loads(CORPUS.read_bytes())['full']
w,o=setup(data)
def segments(e):
    return sorted({(k,t) for ab in e.values() for k,t in ab if t})
def ok(rows,e,cuts,signs,events=None):
    idx={}
    def expr(k,i):
        j=bisect_right(cuts,(k,i))-1
        if j<0 or cuts[j][0]!=k:return 1,rows[k][i],None
        return signs[j],rows[k][i],83+j
    # Constant coordinate -1 never eliminated. Label variables 0..82.
    piv={}
    def add(r,q,v):
        for x,y in q.items():
            a=(r.get(x,0)+y*v)%83
            if a:r[x]=a
            else:r.pop(x,None)
    def equations():
        if events:
            axis=83+len(events)
            for j,(k,t) in enumerate(events):
                prev=j and events[j-1][0]==k
                q=82+j if prev else None
                yield [(83+j,1),(q,1),(axis,-1),(-1,-2*t-1)]
                yield [(rows[k][t],-signs[j]),(q,1),(-1,-t)]
        for (a,i),(b,j) in e.values():
            u,x,m=expr(a,i);v,y,n=expr(b,j)
            yield [(x,u),(y,-v),(m,1),(n,-1),(-1,j-i)]
    for terms in equations():
        r={}
        for z,h in terms:
            if z!=None:add(r,{z:h},1)
        while r:
            z=max(r)
            if z==-1:return False
            if z in piv:add(r,piv[z],-r[z])
            else:
                q={};add(q,r,pow(r[z],-1,83));piv[z]=q;break
    basis={-1:{-1:1}}
    seen=set()
    for x in range(83):
        if x not in piv:r={x:1}
        else:
            r={}
            for y,v in piv[x].items():
                if y!=x:add(r,basis[y],-v)
        key=tuple(sorted(r.items()))
        if key in seen:return False
        seen.add(key);basis[x]=r
    return True
def run(e,n,rows):
    choices=segments(e);kept=[];count=0
    for cuts in combinations_with_replacement(choices,n):
        signs=[1 if j and cuts[j-1][0]==k else -1 for j,(k,t) in enumerate(cuts)]
        count+=1
        if ok(rows,e,cuts,signs):kept.append(cuts)
    return dict(count=count,kept=kept)
if __name__=='__main__':
    for n in range(3):
        d=run(w,n,data)
        print(n,d['count'],len(d['kept']),d['kept'][:6],flush=True)
