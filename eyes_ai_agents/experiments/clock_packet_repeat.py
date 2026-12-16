"""East 2 equality checks and short period certificates for fixed rotating packets."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import gzip
import json
import math
from pathlib import Path

from ortools.sat.python import cp_model
from clock_rotating_packets import check,here,source


def slots(cycles):
    return [(i,x) for i,m in enumerate(cycles) for x in range(m)]


def allowed(slots_,cycles,times):
    return [s for s,(i,x) in enumerate(slots_)
            if all((t+x)%cycles[i] in range(0,cycles[i]-1,2) for t in times)]


def maximize(row,cycles,counts):
    labels=slots(cycles)
    m=cp_model.CpModel()
    assign=[]
    by_slot=[[] for _ in labels]
    for c in range(83):
        vs={s:m.new_bool_var('') for s in allowed(labels,cycles,[i for i,v in enumerate(row) if v==c])}
        m.add_exactly_one(vs.values())
        for s,v in vs.items():by_slot[s].append(v)
        assign.append(vs)
    for vs in by_slot:m.add_exactly_one(vs)
    scores=[]
    for (a,b),weight in counts.items():
        for s,left in assign[a].items():
            i,x=labels[s]
            dst=labels.index((i,(x-35)%cycles[i]))
            if dst not in assign[b] or dst==s:continue
            v=m.new_bool_var('')
            m.add_implication(v,left)
            m.add_implication(v,assign[b][dst])
            scores.append(weight*v)
    m.maximize(sum(scores))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=45
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    log=[];solver.log_callback=log.append
    status=solver.solve(m)
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    deck=[0]*83
    for c,vs in enumerate(assign):
        deck[next(s for s,v in vs.items() if solver.value(v))]=c
    check([row],cycles,[deck])
    coords={c:labels[s] for s,c in enumerate(deck)}
    passed=[]
    for a,b in counts:
        i,x=coords[a];j,y=coords[b]
        if i==j and (x-y)%cycles[i]==35%cycles[i]:passed.append((a,b))
    score=sum(counts[p] for p in passed)
    assert score>=round(solver.objective_value)
    return dict(status=solver.status_name(status),score=score,upper=solver.best_objective_bound,deck=deck,
                passed=passed,branches=solver.num_branches,conflicts=solver.num_conflicts),'\n'.join(log)


def lengths_for(row,chain):
    times=[t-35*j for j,c in enumerate(chain) for t,v in enumerate(row) if v==c]
    return [m for m in [2,*range(3,84,2)] if len({35*j%m for j in range(len(chain))})==len(chain)
            and allowed(slots([m]),[m],times)]


if __name__=='__main__':
    base=here/'clock_rotating_packets.json'
    d=json.loads(base.read_bytes())['result']
    raw=json.loads(source.read_bytes())['full']
    r=raw['E2']
    pairs=Counter(zip(r[39:71],r[74:106]))
    weak=Counter({p:w for p,w in pairs.items() if w>1})
    reports={}
    with gzip.open(Path(__file__).with_suffix('.log.gz'),'wt',encoding='utf8') as f:
        for label,cs in [('weak',weak),('all',pairs),*[(f'{a}/{b}',Counter({(a,b):w})) for (a,b),w in weak.items()]]:
            rep,log=maximize(r[1:],d['cycles'],cs)
            f.write(log)
            reports[label]=rep
    chain=[60,54,64,57]
    assert all((a,b) in pairs for a,b in zip(chain,chain[1:]))
    chain_lengths=lengths_for(r[1:],chain)
    isolated_lengths=lengths_for(raw['E5'][1:],[5])
    assert not set(chain_lengths)&set(isolated_lengths)
    assert min(chain_lengths)+min(isolated_lengths)>83
    # For one repeated permutation, each slot's binary read trace has a
    # least period dividing both 102 and the length of its physical cycle.
    # The only candidate least periods are therefore 1,2,3,6,17,34,51.
    sites=[5,22,55]
    assert [r[t] for t in sites]==[13]*3
    bad={m:next((a,b) for a,b in combinations(sites,2) if (b-a-1)%m==0 or (b-a+1)%m==0)
         for m in range(1,84) if 102%m==0}
    print([(k,v['score'],v['upper']) for k,v in reports.items()],chain_lengths,isolated_lengths,flush=True)
    paths=(source,base,Path(__file__),here/'clock_rotating_packets.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(reports=reports,chain=chain,
        chain_lengths=chain_lengths,E5_eye5_lengths=isolated_lengths,E2_period102_certificate=bad,
        coordinates='All raw[1,end), test E2 raw[39,71) and [74,106). Equality hypotheses only; retained other eight fitted layouts. Fully exposed.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
