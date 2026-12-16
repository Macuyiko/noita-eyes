"""Necessary constraints for ordinary-rotation runs joined by arbitrary interruptions."""
from shuffle_tree import *
from itertools import combinations
def chunks(breaks,starts):
    chunks={};n=0
    for k,i,j in starts:
        seg=0
        for t in range(i,j+1):
            chunks[k,t]=seg
            if (k,t) in breaks:n+=1;seg=n
    return chunks
def test(data,win,segments,flags,detail=False):
    # slot(c,t) = X[segment,c] - t. Any one matched run identifies
    # positions of every aligned label pair throughout, even at its end.
    adj=defaultdict(list)
    for name,(a,i,b,j,n) in win.items():
        labels=set(zip(data[a][i:i+n],data[b][j:j+n]))
        parts={(segments[a,i+t],segments[b,j+t]) for t in range(n+1)}
        for u,v in parts:
            for c,d in labels:
                adj[u,c].append(((v,d),j-i))
                adj[v,d].append(((u,c),i-j))
    seen=set()
    for x in adj:
        if x in seen:continue
        queue=[x];r={x:0};used={(x[0],0)}
        for y in queue:
            for z,delta in adj[y]:
                a=(r[y]+delta)%83
                if z in r:
                    if r[z]!=a:return 'cycle'
                else:
                    if (z[0],a) in used:return 'collision'
                    used.add((z[0],a));queue.append(z);r[z]=a
        seen.update(queue)
    return 'open'
def main():
    win=windows.copy();win['W1S']=('W1',34,'W1',64,32)
    starts=[(k,0,n) for k,n in [('W1',96),('E2',106),('E4',102),('W4',105)]]
    sets=defaultdict(list)
    for site,h in groups.items():sets[h].append(site)
    # Checking only different segment pairs inside each passage is sufficient.
    # Cache identical lists of (segment IDs at left and right).
    seen={};out=[]
    for cost in range(4):
        counts=defaultdict(int);surv=[]
        candidates=combinations(sorted(sets),cost) if cost<3 else [[('E2',25),('E2',73),('E2',104)]]
        for cand in candidates:
            flags=set(x for k in cand for x in sets[k])
            seg=chunks(flags,starts)
            key=tuple(tuple(sorted({(seg[a,i+t],seg[b,j+t]) for t in range(n+1)})) for a,i,b,j,n in win.values())
            if key not in seen:seen[key]=test(data,win,seg,flags)
            result=seen[key]
            counts[result]+=1
            if result=='open':surv.append(cand)
        print(cost,dict(counts),len(seen),surv[:3],flush=True)
        out.append(dict(counts=counts,survivors=surv))
    assert len(out[-1]['survivors'])==1
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,coordinates='raw zero-based header-inclusive common raw0',windows=win,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,path,p,prior]}),indent=1))
if __name__=='__main__':main()
