"""Necessary next-occurrence input-ring inequalities, no key/letter fitting."""
import hashlib,json
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def graph(rows,names,L=114,N=83):
    adj=[0]*L;proofs={};traces=[]
    for name,row in zip(names,rows):
        position=0;previous=0;trace=[]
        for i,value in enumerate(row):
            d=(value-previous)%N or N;before=position;position=(position+d)%L
            if d>L:raise ValueError('Movement exceeds one input revolution')
            for step in range(1,d):
                skipped=(before+step)%L
                if skipped==position:raise ValueError('Revisited destination before emission')
                a,b=sorted([position,skipped]);adj[a]|=1<<b;adj[b]|=1<<a
                proofs.setdefault((a,b),dict(a=a,b=b,panel=name,index=i,interval=[i,i+1],previous_raw=previous,current_raw=value,advance=d,input_before=before,input_after=position,skipped_position=skipped,skipped_step=step))
            trace.append([before,d,position]);previous=value
        traces.append(trace)
    return adj,proofs,traces
def clique(adj,target=38):
    allmask=(1<<len(adj))-1;best=[];starts=0
    for first in range(len(adj)):
        starts+=1;chosen=[first];available=allmask&adj[first]
        while available and len(chosen)<target:
            candidates=[v for v in range(len(adj)) if available>>v&1]
            v=max(candidates,key=lambda v:((adj[v]&available).bit_count(),-v));chosen.append(v);available&=adj[v]
        if len(chosen)>len(best):best=chosen
        if len(best)>=target:break
    return dict(positions=best,starts=starts,target=target,found_target=len(best)>=target,lower_bound=len(best))
def evaluate(rows,names):
    adj,proofs,traces=graph(rows,names);search=clique(adj);w=search['positions'];pairs=[proofs[tuple(sorted([a,b]))] for i,a in enumerate(w) for b in w[i+1:]]
    return dict(search=search,edges=len(proofs),graph_sha256=digest([hex(x) for x in adj]),trace_sha256=digest(traces),certificates=pairs,conclusion='EXCLUDES_K_LE_37_FOR_OBSERVED_MOVES_LE_83' if search['found_target'] else 'LOWER_BOUND_ONLY_CAP37_UNKNOWN')
def encode(ring,messages,N=83):
    rows=[];traces=[];L=len(ring)
    for text in messages:
        offset=0;row=[];trace=[]
        for c in text:
            before=offset%L;d=next(d for d in range(1,L+1) if ring[(before+d)%L]==c);offset+=d;row.append(offset%N);trace.append([before,d,offset%L])
        rows.append(row);traces.append(trace)
    return rows,traces
