"""Capacity of six starting states for words repeated in the three-way overlap."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import hashlib,json,random
from ortools.sat.python import cp_model
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
tracks=[rows[n][a:a+30] for n,a in [('E4',68),('E5',69),('W4',71)]]
assert all(len(t)==30 for t in tracks)
def bins(tracks,length,states):
    counts=Counter(frozenset(tuple(t[j:j+length]) for t in tracks)
                   for j in range(len(tracks[0])-length+1))
    types=list(counts)
    groups=[]
    def extend(group,used,start):
        if group:groups.append(group)
        for j in range(start,len(types)):
            nxt=used|types[j]
            if len(nxt)<=states:extend(group+(j,),nxt,j+1)
    extend((),frozenset(),0)
    return counts,types,groups
def measure(length,states):
    counts,types,groups=bins(tracks,length,states)
    model=cp_model.CpModel()
    use=[model.new_bool_var("") for g in groups]
    for j in range(len(types)):
        model.add_exactly_one(v for v,g in zip(use,groups) if j in g)
    model.minimize(sum(use))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=30
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with (here/f'triple_word_capacity_{length}_{states}.log').open('w') as f:
        solver.log_callback=f.write
        status=solver.solve(model)
        f.write(solver.response_stats())
    assert status==cp_model.OPTIMAL
    best=max(groups,key=lambda g:sum(counts[types[i]] for i in g))
    starts=[j for j in range(31-length) if frozenset(tuple(t[j:j+length]) for t in tracks) in [types[i] for i in best]]
    cap=len(starts)
    return dict(length=length,states=states,minimum_distinct=int(solver.objective_value),
                maximum_frequency=cap,max_example_offsets=starts,
                minimizing_partition=[[sorted(types[i]) for i in g] for v,g in zip(use,groups) if solver.value(v)])
def control():
    rng=random.Random(1440)
    for _ in range(20):
        ts=[[rng.randrange(5) for _ in range(7)] for _ in range(3)]
        counts,types,groups=bins(ts,1,3)
        expected=set()
        for mask in range(1,1<<len(types)):
            inds=tuple(j for j in range(len(types)) if mask>>j&1)
            if len(set().union(*(types[j] for j in inds)))<=3:expected.add(inds)
        assert set(groups)==expected
control()
result=[measure(length,k) for k in (3,4,5,6,7) for length in (1,2,3)]
print([(r['states'],r['length'],r['minimum_distinct'],r['maximum_frequency']) for r in result])
(here/'triple_word_capacity.json').write_text(json.dumps(dict(results=result,coords='full raw0 spans E4[68:98), E5[69:99), W4[71:101); offsets relative to these starts',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
