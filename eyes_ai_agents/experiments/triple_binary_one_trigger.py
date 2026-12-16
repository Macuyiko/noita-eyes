"""Realize both relative changes with one physical pair of binary shuffle rules."""
from collections import defaultdict,Counter
from pathlib import Path
import hashlib,json,random,itertools
from triple_binary_cut import components,constraints,here,src,rows,tracks
from ortools.sat.python import cp_model
catalog=here/'triple_binary_cut.json'
def build(item,k=26):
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
    local=[set() for _ in pieces]
    for track in reads:
        for node,t,alt in track:
            i,z=lookup[node]
            local[i].add((z+t)%83)
    if any(any((x+1)%83 in shape for x in shape) for shape in local):return
    domains=[set(range(83)) for _ in pieces]
    domains[0]={0}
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
    enabled=[model.new_bool_var('') for _ in range(83)]
    for i in range(83):model.add(enabled[i]+enabled[(i+1)%83]<=1)
    model.add(sum(enabled)<=k)
    for i,shape in enumerate(local):
        for o in shape:model.add_element((shifts[i]+o) if not o else slot(next(iter(pieces[i])),(o-pieces[i][next(iter(pieces[i]))])%83),enabled,1)
    model.add(rare[0]==rare[1])
    swap=[slot((0,a),10) for a in hs[0]]
    # Every input uses exactly one row. This sufficient guard simplifies
    # no-doubles: both B reads will stay in place until the final cut.
    for v in rare:
        for u in list(ordinary.values())+swap:model.add(v!=u)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=5
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    log=[]
    solver.log_callback=log.append
    status=solver.solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return solver.status_name(status)
    allowed={i for i in range(83) if solver.value(enabled[i])}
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
    (here/'triple_binary_one_trigger.log').write_text(''.join(log)+solver.response_stats())
    return dict(roots=roots,heads=words,B_heads=sorted(bheads),swap_map=swap_map,K=k,allowed=sorted(allowed))
if __name__=='__main__':
    options=json.loads(catalog.read_bytes())['placements']
    random.Random(1449).shuffle(options)
    stats=Counter();key=None
    for n,item in enumerate(options):
        r=build(item)
        if isinstance(r,dict):key=r;break
        stats[str(r)]+=1
        if sum(v for k,v in stats.items() if k!='None')==15:break
    print(n,stats,bool(key))
    (here/'triple_binary_one_trigger.json').write_text(json.dumps(dict(key=key,tested=n+1,stats=stats,coords='independent entry decks: E4[57:102), W4[59:105), E5[58:103), retrospective raw0',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,catalog,Path(__file__),here/'triple_binary_cut.py')})))


