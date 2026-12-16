import numpy as np
from numba import njit


@njit
def filter_words(frames,codes,edges,start,ends,own,size,pos,rev,state0,gap,inv,baseline):
    passed=np.zeros(len(codes),dtype=np.bool_)
    for it,code in enumerate(codes):
        ok=np.ones((len(size),83),dtype=np.bool_)
        state=state0.copy();tags=baseline.copy()
        for j,c in enumerate(gap):
            bit=(code>>j)&1;back=np.argsort(state);g=own[c];anyfit=False
            for z in range(size[g]):
                if not ok[g,z]:continue
                h=back[pos[c,z]];l=inv[bit,h]
                if tags[g,z,h] in (2-bit,3) or tags[g,z,l] in (1,2) or l==h:
                    ok[g,z]=False;continue
                tags[g,z,h]=bit+1;tags[g,z,l]=3;anyfit=True
            if not anyfit:break
            state=state[np.argsort(inv[bit])]
        else:
            f=frames[code];fi=np.argsort(f);lo=0
            for group,hi in zip(start,ends):
                found=False
                for z in range(size[group]):
                    if not ok[group,z]:continue
                    chart=np.full(len(size),-1);chart[group]=z
                    for ie in range(lo,hi):
                        x,y,d=edges[ie];u=pos[x,chart[own[x]]]
                        target=rev[y,f[u] if d==0 else fi[u]];g=own[y]
                        if target<0 or not ok[g,target] or (chart[g]>=0 and chart[g]!=target):break
                        chart[g]=target
                    else:found=True;break
                if not found:break
                lo=hi
            else:passed[it]=True
    return codes[passed]


def check(frames,domain,component,requests,state0,inv,rows,key,heads,control_seed):
    from collections import defaultdict
    import random
    groups=sorted(set(component.values()))
    own=np.array([groups.index(component[c]) for c in range(83)])
    size=np.array([len(domain[g]) for g in groups]);pos=np.full((83,83),-1);rev=pos.copy()
    baseline=np.zeros((len(size),83,83),dtype=np.int8)
    for c,v in domain.items():
        g=own[c]
        for z,s in enumerate(v):
            pos[c,z]=s;rev[c,s]=z
            for chart,k in requests[c]:
                h=chart[s];baseline[g,z,h]=k+1;baseline[g,z,inv[k][h]]=3
    def run(codes,arcs,gap):
        adj=defaultdict(list)
        for i,(x,y) in enumerate(arcs):
            adj[own[x]].append((i,x,y,0));adj[own[y]].append((i,y,x,1))
        seen=set();used=set();ops=[];start=[];ends=[]
        for g in sorted(adj,key=lambda t:size[t]):
            if g in seen:continue
            start.append(g);queue=[g];seen.add(g)
            while queue:
                for i,x,y,d in adj[queue.pop()]:
                    if i in used:continue
                    used.add(i);ops.append((x,y,d));n=own[y]
                    if n not in seen:seen.add(n);queue.append(n)
            ends.append(len(ops))
        return filter_words(frames,codes,np.array(ops,dtype=int).reshape(-1,3),np.array(start,dtype=int),np.array(ends,dtype=int),own,size,pos,rev,state0,np.array(gap,dtype=int),np.array(inv),baseline)
    rng=random.Random(control_seed)
    for j in range(16):
        h=heads[:50]+rng.choices([i for i,k in enumerate(key['tags']) if k],k=14)
        h+=h[34:57];deck=np.array(key['root']);ct=[]
        for i in h:ct.append(deck[i]);deck=deck[np.argsort(inv[key['tags'][i]-1])]
        code=sum((key['tags'][h[t]]-1)<<(t-50) for t in range(50,64))
        assert len(run(np.array([code]),list(zip(ct[34:57],ct[64:87])),ct[50:64]))==1
    gap=rows[50:64];codes=run(np.arange(len(frames)),[],gap)
    counts=[len(codes)];options=None
    for i in range(23):
        if not len(codes):break
        prefix=list(zip(rows[34:34+i],rows[64:64+i]));x=rows[34+i]
        kept=run(codes,prefix+[(x,rows[64+i])],gap)
        counts.append(len(kept))
        if not len(kept):
            options=[y for y in range(83) if len(run(codes,prefix+[(x,y)],gap))]
        codes=kept
    print('joint',counts,options,flush=True)
    return dict(counts=counts,first_rejection_options=options)
