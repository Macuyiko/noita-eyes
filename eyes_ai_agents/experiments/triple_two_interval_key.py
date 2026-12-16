"""Realize both relative changes with one physical pair of binary shuffle rules."""
from collections import defaultdict,Counter
from pathlib import Path
import hashlib,json,random,itertools
from triple_binary_cut import components,constraints,here,src,rows,tracks
from ortools.sat.python import cp_model
catalog=here/'triple_binary_cut.json'
def build(item,allowed):
    h,j,m=item
    hs={0:{int(a):b for a,b in h.items()},2:{int(a):b for a,b in j.items()}}
    edges=constraints(hs)+[((0,a),(2,b),10-41) for a,b in m]
    reads=[[],[],[]]
    for p,(row,start) in enumerate([(rows['E4'][57:102],57),(rows['W4'][59:105],59),(rows['E5'][58:103],58)]):
        for t,c in enumerate(row):
            event={0:10,1:-1,2:41}[p]
            label=hs[p].get(c,c) if p in hs and t>event else c
            node=(p,label)
            edges.append((node,node,0))
            reads[p].append((node,t,t==event))
    pieces=components(edges)
    if pieces is None:return
    lookup={node:(i,z) for i,part in enumerate(pieces) for node,z in part.items()}
    # A full odd-length cycle has a maximal no-double head set 0,2,...,80.
    k=len(allowed)
    domains=[set(range(83)) for _ in pieces]
    for track in reads:
        for node,t,alt in track:
            i,z=lookup[node]
            domains[i]&={(u-z-t)%83 for u in allowed}
    if not all(domains):return
    model=cp_model.CpModel()
    shifts=[model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(d)),'') for d in domains]
    cache={}
    def slot(node,t=0):
        i,z=lookup[node];a=(z+t)%83
        if (i,a) not in cache:
            v=model.new_int_var(0,82,'')
            model.add_modulo_equality(v,shifts[i]+a,83);cache[i,a]=v
        return cache[i,a]
    for p in range(3):model.add_all_different([slot(node) for node in lookup if node[0]==p])
    ordinary={};rare=[]
    for track in reads:
        for node,t,alt in track:
            v=slot(node,t)
            if alt:rare.append(v)
            else:ordinary[v.index]=v
    model.add(rare[0]==rare[1])
    swap=[slot((0,a),10) for a in hs[0]]
    # Every input uses exactly one row. This sufficient guard simplifies
    # no-doubles: both B reads will stay in place until the final cut.
    for v in rare:
        for u in list(ordinary.values())+swap:model.add(v!=u)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=2
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    log=[]
    solver.log_callback=log.append
    status=solver.solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return solver.status_name(status)
    roots=[]
    for p in range(3):
        deck=[None]*83
        for node in lookup:
            if node[0]==p:deck[solver.value(slot(node))]=node[1]
        free=iter(sorted(set(range(83))-set(deck)))
        roots.append([next(free) if c is None else c for c in deck])
    swap_map={solver.value(slot((0,a),10)):solver.value(slot((0,b),10)) for a,b in hs[0].items()}
    bheads={solver.value(v) for v in rare}
    words=[]
    for p,(deck,track) in enumerate(zip(roots,[rows['E4'][57:102],rows['W4'][59:105],rows['E5'][58:103]])):
        deck=deck.copy();w=[]
        for c in track:
            i=deck.index(c);assert i in allowed
            w.append(i)
            if i in bheads:
                for a,b in swap_map.items():
                    if a<b:deck[a],deck[b]=deck[b],deck[a]
            deck=deck[-1:]+deck[:-1]
        words.append(w)
    aligned=[words[0],words[1][:8]+words[1][9:],words[2]]
    diff=[i for i,col in enumerate(zip(*aligned)) if len(set(col))>1]
    assert diff==[10,41] and aligned[1][10]==aligned[2][10] and aligned[0][41]==aligned[1][41]
    assert set(words[1]).isdisjoint(bheads)
    for i in allowed:assert ((swap_map.get(i,i) if i in bheads else i)+1)%83 not in allowed
    (here/'triple_two_interval_key.log').write_text(''.join(log)+solver.response_stats())
    return dict(roots=roots,heads=words,B_heads=sorted(bheads),swap_map=swap_map,K=k,allowed=sorted(allowed))
from triple_contiguous_projection import head_shapes
from triple_two_intervals import interval_masks,rot,ALL
from functools import lru_cache
if __name__=='__main__':
    masks=[]
    for s,h in interval_masks():
        normalized=sum(1<<j for j in range(83) if h>>(s*j%83)&1)
        masks.append((s,h,normalized))
    @lru_cache(None)
    def shape_support(shape):
        bits=0
        for i,(_,_,mask) in enumerate(masks):
            possible=mask
            for v in shape:possible&=rot(mask,-v)
            if possible:bits|=1<<i
        return bits
    items=json.loads(catalog.read_bytes())['placements']
    order=list(range(len(items)));random.Random(1450).shuffle(order)
    stats=Counter();key=None;first=None
    budget=35
    for index in order:
        g=head_shapes(items[index])
        if g is None:continue
        valid=(1<<len(masks))-1
        shapes=[x|y for x,y in zip(g[-2],g[-1])]
        for shape in sorted(shapes,key=len,reverse=True):
            if len(shape)>1:valid&=shape_support(tuple(sorted(v-min(shape) for v in shape)))
            if not valid:break
        if not valid:continue
        stats['surviving_placements']+=1
        for mid,(s,h,mask) in enumerate(masks):
            if not valid>>mid&1:continue
            stats['mask_pairs']+=1
            if budget:
                budget-=1
                ans=build(items[index],{v for v in range(83) if mask>>v&1})
                if isinstance(ans,dict):
                    key=ans;first=dict(placement=index,stride=s,physical_mask=h);break
                stats[str(ans)]+=1
        if key:break
    print(stats,first,bool(key))
    (here/'triple_two_interval_key.json').write_text(json.dumps(dict(key=key,first=first,counts=stats,coords='N1449 three late private-entry tapes. Returned decks in normalized +1 coordinates; multiply slots and cut by stride for physical intervals.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,catalog,Path(__file__),here/'triple_two_intervals.py',here/'triple_contiguous_projection.py')})))
