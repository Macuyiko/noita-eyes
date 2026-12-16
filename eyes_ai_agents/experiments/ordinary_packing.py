from ordinary_clique import *
def minima(rows,n):
    T={}
    total=0
    for c in range(n):
        t=[mask(i%n for i,b in enumerate(a) if b==c) for a in rows]
        for k in range(len(rows),-1,-1):
            opts=set()
            for group in itertools.combinations(t,k):
                v=0
                for m in group:v|=m
                if not v&rot(v,1,n):opts.add(v)
            if opts:break
        total+=len(rows)-k
        T[c]=sorted(opts)
    return total,T
def search(T,n):
    keys=sorted(T,key=lambda c:-min(x.bit_count() for x in T[c]))
    variants={c:[(x,k,rot(x,k,n)) for x in T[c] for k in range(n)] for c in keys}
    best=[];nodes=0
    def step(chosen,free,forbidden,taken):
        nonlocal best,nodes
        nodes+=1
        if len(chosen)>len(best):best=chosen
        for i,(c,domain) in enumerate(free):
            if len(chosen)+len(free)-i<=len(best):return
            for x,k,v in domain if chosen else domain[::n]:
                f=forbidden|rot(v,1,n)|rot(v,n-1,n)
                a=taken|(1<<k)
                nxt=[]
                for j in range(i+1,len(free)):
                    d,w=free[j]
                    ww=[z for z in w if not (z[2]&f or a>>z[1]&1)]
                    if ww:nxt.append((d,ww))
                    elif len(chosen)+1+len(nxt)+len(free)-j-1<=len(best):break
                else:step(chosen+[(c,x,k)],nxt,f,a)
    step([],list(variants.items()),0,0)
    return len(best),nodes,best
if __name__=='__main__':
    for s in (0,1):
        total,T=minima([x[s:] for x in json.loads(C.read_bytes())['full'].values()],83)
        for threshold in (10,9,8):
            group={c:v for c,v in T.items() if min(x.bit_count() for x in v)>=threshold}
            a,b,z=search(group,83)
            print(s,total,threshold,len(group),a,b,total+len(group)-a,flush=True)
