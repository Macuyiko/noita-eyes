"""Cycle-length certificates and local predictions for a fixed arbitrary permutation."""
from collections import defaultdict
from functools import reduce
from itertools import combinations
from math import gcd,lcm
from hashlib import sha256
import json
from pathlib import Path
from paperclip_hidden_predecessor import CORPUS,ties,WINDOWS

def components(eqs):
    adj=defaultdict(list)
    for x,y,d in eqs:adj[x].append((y,d));adj[y].append((x,-d))
    done=set();blocks=[]
    for root in sorted(adj):
        if root in done:continue
        pos={root:0};q=[root];g=0
        for x in q:
            for y,d in adj[x]:
                if y not in pos:pos[y]=pos[x]+d;q.append(y)
                else:g=gcd(g,pos[x]+d-pos[y])
        done.update(q)
        lengths=[n for n in range(1,84) if g%n==0 and len({v%n for v in pos.values()})==len(pos)]
        blocks.append((pos,lengths))
    return blocks

def pack(blocks,period):
    opts=[(pos,[n for n in lens if period%n==0]) for pos,lens in blocks]
    if any(not lens for pos,lens in opts):return
    opts.sort(key=lambda z:(len(z[1]),-len(z[0])))
    def place(i,rings):
        if i==len(opts):return rings
        pos,lens=opts[i]
        for j,(n,slots) in enumerate(rings):
            if n not in lens:continue
            for t in range(n):
                vals={(v+t)%n:k for k,v in pos.items()}
                if set(vals)&set(slots):continue
                ans=place(i+1,rings[:j]+[(n,slots|vals)]+rings[j+1:])
                if ans:return ans
        for n in lens:
            if n+sum(m for m,_ in rings)>83:continue
            ans=place(i+1,rings+[(n,{v%n:k for k,v in pos.items()})])
            if ans:return ans
    return place(0,[])

def main():
    data=json.loads(CORPUS.read_bytes())['full'];eqs=ties(data)
    edges={(data[a][t],data[b][u],u-t) for es in eqs.values() for (a,t),(b,u) in es}
    blocks=components(edges)
    for p in range(1,2000):
        rings=pack(blocks,p)
        if rings:break
    else:raise RuntimeError('no period found')
    free=iter(sorted(set(range(83))-{x for pos,_ in blocks for x in pos}))
    cycles=[[slots[t] if t in slots else next(free) for t in range(n)] for n,slots in rings]
    cycles.extend([c] for c in free)
    ring={x:(cy,i) for cy in cycles for i,x in enumerate(cy)}
    def jump(x,d):
        cy,i=ring[x];return cy[(i+d)%len(cy)]
    assert len(ring)==83 and all(jump(x,d)==y for x,y,d in edges)
    assert lcm(*(len(c) for c in cycles))==p
    predictions=[];orbit=[]
    for pos,lens in blocks:
        if len(lens)!=1:continue
        n=lens[0];inv={v%n:x for x,v in pos.items()}
        decoded=[(k,t,(pos[x]-t+1)%n) for k,row in data.items() for t,x in enumerate(row[1:],1) if x in pos]
        orbit.append(dict(length=n,positions={x:y%n for x,y in pos.items()},reads=decoded))
    for k,(a,t,b,u,size) in WINDOWS.items():
        anchors=set(eqs[k])
        for i in range(size):
            if ((a,t+i),(b,u+i)) in anchors:continue
            x=data[a][t+i];y=data[b][u+i]
            for pos,lens in blocks:
                if x not in pos or not lens:continue
                possibilities=[]
                for n in lens:
                    inv={v%n:z for z,v in pos.items()}
                    possibilities.append(inv.get((pos[x]+u-t)%n))
                if None not in possibilities and len(set(possibilities))==1:
                    predictions.append(dict(window=k,source=[a,t+i,x],target=[b,u+i,y],predicted=possibilities[0]))
    path=Path(__file__)
    print('period',p,'cycles',[len(c) for c in cycles if len(c)>1],'forced',[(o['length'],o['positions'],len(o['reads']),len(set(h for k,t,h in o['reads']))) for o in orbit], 'calls',predictions,flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(period=p,cycles=cycles,forced=orbit,calls=predictions,coordinates='raw zero-based header-inclusive; phase zero at raw1',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('paperclip_hidden_predecessor.py'),path.with_name('paperclip_three_distances.py'))}),indent=1))

if __name__=='__main__':main()
