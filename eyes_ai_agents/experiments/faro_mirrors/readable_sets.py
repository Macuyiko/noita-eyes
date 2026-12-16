"""Optimal synchronized readable-set changes, with free initial occupancy."""
import hashlib
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path

from ortools.graph.python import min_cost_flow
from swap_predictions import ROOT, history


def solve(requests, n, k, peak):
    # One unit of flow per readable slot. A token may stay occupied freely.
    # All token changes between two layers share a gate of capacity peak.
    graph=min_cost_flow.SimpleMinCostFlow()
    last=len(requests)
    source=2*n*last+2*last
    sink=source+1
    supplies=defaultdict(int,{source:k,sink:-k})
    stored=[]
    for t,needed in enumerate(requests):
        layer=[]
        for q in range(n):
            a=2*(t*n+q)
            b=a+1
            required=int(q in needed)
            arc=graph.add_arc_with_capacity_and_unit_cost(a,b,1-required,0)
            supplies[a]-=required
            supplies[b]+=required
            layer.append((arc,required))
            if t==0:
                graph.add_arc_with_capacity_and_unit_cost(source,a,1,0)
            if t==last-1:
                graph.add_arc_with_capacity_and_unit_cost(b,sink,1,0)
            else:
                gate=2*n*last+2*t
                graph.add_arc_with_capacity_and_unit_cost(b,a+2*n,1,0)
                graph.add_arc_with_capacity_and_unit_cost(b,gate,1,0)
                graph.add_arc_with_capacity_and_unit_cost(gate+1,a+2*n,1,0)
        if t<last-1:
            graph.add_arc_with_capacity_and_unit_cost(gate,gate+1,peak,1)
        stored.append(layer)
    for v,d in supplies.items():
        graph.set_node_supply(v,d)
    status=graph.solve()
    if status==graph.INFEASIBLE:
        return None
    assert status==graph.OPTIMAL,status
    sets=[{i for i,(arc,base) in enumerate(layer) if base+graph.flow(arc)} for layer in stored]
    changes=[len(a-b) for a,b in zip(sets,sets[1:])]
    assert all(needed<=s and len(s)==k for needed,s in zip(requests,sets))
    assert max(changes,default=0)<=peak and sum(changes)==graph.optimal_cost()
    return sets,sum(changes)


def check():
    rng=random.Random(1370)
    for _ in range(100):
        n=rng.randrange(3,8)
        k=rng.randint(1,n)
        peak=rng.randint(0,k)
        req=[set(rng.sample(range(n),rng.randint(1,k))) for _ in range(6)]
        states=list(map(frozenset,itertools.combinations(range(n),k)))
        costs={s:0 for s in states if req[0]<=s}
        for wanted in req[1:]:
            costs={s:min((c+len(s-old) for old,c in costs.items() if c<1000 and len(s-old)<=peak),default=1000)
                   for s in states if wanted<=s}
        result=solve(req,n,k,peak)
        assert (result[1] if result else 1000)==min(costs.values())


def replay(rows,sets,labels):
    cache=[{labels[i] for i in s} for s in sets]
    lower=sorted(cache[0])+sorted(set(labels)-cache[0])
    slots={q:i for i,q in enumerate(lower)}
    decks={p:[66]+lower.copy() for p in rows}
    moves=[]
    for i,s in enumerate(cache):
        swaps=[]
        if i:
            for a,b in zip(sorted(cache[i-1]-s),sorted(s-cache[i-1])):
                u,v=slots[a],slots[b]
                swaps.append((u,v))
                slots[a],slots[b]=v,u
        moves.append(swaps)
        for p,row in rows.items():
            t=i+2
            if t>=len(row):
                continue
            deck=decks[p]
            for u,v in swaps:
                deck[u+1],deck[v+1]=deck[v+1],deck[u+1]
            h=deck.index(row[t])-1
            assert 0<=h<len(s)
            deck[0],deck[h+1]=deck[h+1],deck[0]
    return hashlib.sha256(json.dumps([lower,moves]).encode()).hexdigest()


def census(rows):
    labels=sorted(set(range(83))-{66})
    req=[set() for _ in range(max(map(len,rows.values()))-2)]
    for row in rows.values():
        for t,q in history(row)[0].items():
            req[t-2].add(labels.index(q))
    out={}
    for k in (26,37,60):
        for b in range(10):
            result=solve(req,82,k,b)
            if result:
                break
        assert result
        sets,cost=result
        unrestricted=solve(req,82,k,k)
        out[k]=dict(peak=b,total_at_peak=cost,unrestricted_total=unrestricted[1],
                    peak_key=replay(rows,sets,labels),total_key=replay(rows,unrestricted[0],labels))
    for peak in (1,2):
        lo,hi=max(map(len,req))-1,82
        while hi-lo>1:
            mid=(hi+lo)//2
            if solve(req,82,mid,peak):
                hi=mid
            else:
                lo=mid
        sets,total=solve(req,82,hi,peak)
        out[f'peak{peak}']=dict(minimum_width=hi,total=total,key=replay(rows,sets,labels))
    return out


if __name__=='__main__':
    check()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    labels=sorted(set(range(83))-{66,5})
    rng=random.Random(1370)
    maps={}
    control={}
    for p,row in rows.items():
        if row[3] not in maps:
            maps[row[3]]=dict(zip(labels,rng.sample(labels,len(labels))))|{66:66,5:5}
        control[p]=[maps[row[3]][x] for x in row]
    output=dict(actual=census(rows),control=census(control),groups={p:r[3] for p,r in rows.items()},
                coordinates='raw [2,end) with shared post-raw1 top66; free initial readable set and common clock',
                hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [path,Path(__file__),Path(__file__).with_name('swap_predictions.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
    for label in ['actual','control']:
        print(label,{k:{a:b for a,b in v.items() if 'key' not in a} for k,v in output[label].items()})
