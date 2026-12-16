"""Minimum cross-bank exchanges, with free within-bank permutations and unknown letter partition."""
import hashlib
import json
from itertools import combinations
from pathlib import Path
import ast

import numpy as np
from numba import njit
from ortools.graph.python import min_cost_flow

HERE=Path(__file__).resolve().parent


@njit
def masks(edges,first,last,k,n,cutoff):
    m=len(first);out=[]
    level=np.zeros(m,np.bool_)
    a_to_b=0;b_to_a=0
    f=0;l=0;seen=first.sum();na=0
    best=10000
    for i in range(1<<m):
        mask=i^(i>>1)
        if i:
            a=0
            digit=i&-i
            while digit>1:a+=1;digit>>=1
            step=1 if (mask>>a)&1 else -1
            for b in range(m):
                if a==b:continue
                if level[b]:
                    a_to_b-=step*edges[b,a];b_to_a-=step*edges[a,b]
                else:
                    a_to_b+=step*edges[a,b];b_to_a+=step*edges[b,a]
            level[a]=not level[a];na+=step;f+=step*first[a];l+=step*last[a]
        if na>k or m-na>n-k:continue
        # First-sighting costs supplement transitions between sightings.
        # Apply the same bound in reverse time (free final configuration).
        lower=max(a_to_b+max(0,seen-f-(n-k)),b_to_a+max(0,f-k),
                  b_to_a+max(0,seen-l-(n-k)),a_to_b+max(0,l-k))
        best=min(best,lower)
        if lower<=cutoff:out.append(mask)
    return best,out


def summaries(pt,ct):
    m=max(pt)+1
    edges=np.zeros((m,m),np.int64)
    first=np.zeros(m,np.int64);last=first.copy()
    prev={}
    for ch,c in zip(pt,ct):
        if c in prev:edges[prev[c],ch]+=1
        else:first[ch]+=1
        prev[c]=ch
    for ch in prev.values():last[ch]+=1
    return edges,first,last


def physical(pt,ct,mask,n,k):
    # k units each track one card currently in bank A. Keeping the same
    # label between times costs zero. Relabeling one unit costs one exchange.
    solver=min_cost_flow.SimpleMinCostFlow()
    T=len(ct);origin=2*T*n;end=origin+1
    supply={origin:k,end:-k}
    def add(a,b,low,hi,cost):
        idx=solver.add_arc_with_capacity_and_unit_cost(a,b,hi-low,cost)
        if low:supply[a]=supply.get(a,0)-low;supply[b]=supply.get(b,0)+low
        return idx
    arcs=[]
    for t,(a,c) in enumerate(zip(pt,ct)):
        ids=[]
        for x in range(n):
            u=2*(t*n+x);lo=int(x==c and bool(mask>>a&1));hi=int(x!=c or bool(mask>>a&1))
            ids.append((add(u,u+1,lo,hi,0),lo))
            if t==0:add(origin,u,0,1,0)
            if t+1==T:add(u+1,end,0,1,0)
            else:
                hub=end+1+t
                add(u+1,u+2*n,0,1,0)
                add(u+1,hub,0,1,1)
                add(hub,u+2*n,0,1,0)
        arcs.append(ids)
    for v,s in supply.items():solver.set_node_supply(v,s)
    assert solver.solve()==solver.OPTIMAL
    banks=[{i for i,(arc,lo) in enumerate(ids) if solver.flow(arc)+lo} for ids in arcs]
    assert all(len(s)==k and ((c in s)==bool(mask>>a&1)) for a,c,s in zip(pt,ct,banks))
    swaps=[[sorted(a-b),sorted(b-a)] for a,b in zip(banks,banks[1:])]
    cost=sum(len(a) for a,b in swaps)
    assert cost==solver.optimal_cost()
    return dict(cost=cost,initial=sorted(banks[0]),exchanges=[(i,x,y) for i,(x,y) in enumerate(swaps) if x])


def main():
    qsrc=HERE/'naugam_transcribing_scan.py';source=HERE.parent/'data/corpus.json'
    q=next(ast.literal_eval(n.value) for n in ast.parse(qsrc.read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='QUOTE')
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    row=data['E3'];text=q.replace('\n',' ')[41:41+len(row)]
    abc=sorted(set(text),key=lambda c:(text.count(c),c));pt=[abc.index(c) for c in text]
    # Tiny independent dynamic program over all assignments of cards to bank A.
    import random
    rng=random.Random(1624)
    for _ in range(15):
        p=rng.choices(range(3),k=12);c=rng.choices(range(6),k=12);mask=rng.randrange(8)
        layouts=list(map(frozenset,combinations(range(6),3)));cost={s:0 for s in layouts}
        for a,x in zip(p,c):
            cost={s:min(v+len(s-prior) for prior,v in cost.items()) for s in layouts if (x in s)==bool(mask>>a&1)}
        expected=min(cost.values());assert physical(p,c,mask,6,3)['cost']==expected
    results=[]
    for shift in (0,1,7,17,34,51,68,85,119):
        stream=row[shift:]+row[:shift];summary=summaries(pt,stream)
        lower,_=masks(*summary,41,83,-1)
        _,eligible=masks(*summary,41,83,lower)
        # A construction reaching the global necessary bound proves optimality.
        # Keep a bounded, deterministic search for a witness.
        trials=[]
        for mask in eligible[:12]:
            fit=physical(pt,stream,mask,83,41);trials.append((mask,fit['cost']))
            if len(trials)==1 or fit['cost']<best['cost']:best=fit;winner=mask
            if best['cost']==lower:break
        results.append(dict(shift=shift,lower=lower,eligible=len(eligible),mask=winner,upper=best,trials=trials))
        print(shift,lower,best['cost'],len(eligible),flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=results,alphabet=abc,coordinates='E3 raw0:137 and literal source offset41',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,qsrc,Path(__file__))})))

if __name__=='__main__':main()
