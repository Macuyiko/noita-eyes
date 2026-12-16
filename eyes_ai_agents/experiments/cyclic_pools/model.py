"""Necessary pair alternation only; no plaintext or sufficient partition solver."""
import hashlib,json
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def graph(rows,names,bases,n=83):
    adj=[0]*n;certs={}
    for a in range(n):
        for b in range(a+1,n):
            found=None
            for row,name,base in zip(rows,names,bases):
                last=None;previous=None
                for j,c in enumerate(row):
                    if c!=a and c!=b:continue
                    if c==last:
                        i=base+previous;k=base+j;found=dict(a=a,b=b,panel=name,repeated=c,endpoints=[i,k],interval=[i,k+1]);break
                    last=c;previous=j
                if found:break
            if found:adj[a]|=1<<b;adj[b]|=1<<a;certs[a,b]=found
    return adj,certs
def greedy(adj,eligible,target=31):
    eligible=sorted(eligible);mask=sum(1<<c for c in eligible);best=[];starts=0
    for first in eligible:
        starts+=1;chosen=[first];candidates=mask&adj[first]
        while candidates and len(chosen)<target:
            values=[c for c in eligible if candidates&(1<<c)];c=max(values,key=lambda c:((adj[c]&candidates).bit_count(),-c));chosen.append(c);candidates&=adj[c]
        if len(chosen)>len(best):best=chosen
        if len(best)>=target:break
    return dict(witness=best,starts=starts,target=target,found_target=len(best)>=target,lower_bound=len(best))
def evaluate(rows,names,bases):
    adj,certs=graph(rows,names,bases);eligible=sorted(set(c for row in rows for c in row));search=greedy(adj,eligible);w=search['witness'];pairs=[certs[min(a,b),max(a,b)] for i,a in enumerate(w) for b in w[i+1:]]
    return dict(search=search,eligible=eligible,incompatible_pairs=len(certs),graph_sha256=digest([hex(x) for x in adj]),certificates=pairs,conclusion='EXCLUDES_K_LE_30' if search['found_target'] else 'LOWER_BOUND_ONLY_CAP30_UNKNOWN')
