import json
from hashlib import sha256
from pathlib import Path
from ortools.sat.python import cp_model
from homophone_rounds import CORPUS,partitions,verify

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    rows=[v[1:] for v in data.values()]
    gs=partitions(rows,list(range(83)),'bag')
    masks={sum(1<<x for x in g):g for g in gs}
    small={b^(1<<x) for b,g in masks.items() for x in g}
    maximal=[g for b,g in masks.items() if b not in small]
    uncovered=set(range(83));greedy=[]
    while uncovered:
        g=max(maximal,key=lambda g:len(uncovered.intersection(g)))
        greedy.append(g);uncovered-=set(g)
    print(len(gs),len(maximal),'greedy',len(greedy),flush=True)
    m=cp_model.CpModel()
    vars=[m.new_bool_var('set') for _ in maximal]
    for x in range(83):m.add_bool_or([v for g,v in zip(maximal,vars) if x in g])
    m.minimize(sum(vars))
    for g,v in zip(maximal,vars):m.add_hint(v,int(g in greedy))
    s=cp_model.CpSolver();s.parameters.num_search_workers=16;s.parameters.max_time_in_seconds=45
    s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False
    p=Path(__file__)
    with p.with_suffix('.log').open('w',encoding='utf8') as log:
        s.log_callback=lambda msg:log.write(msg+'\n')
        st=s.solve(m)
    sol=[g for g,v in zip(maximal,vars) if s.value(v)] if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) else greedy
    left=set(range(83));groups=[]
    for g in sol:
        z=sorted(left.intersection(g))
        if z:groups.append(z)
        left-=set(g)
    assert not left
    verify(groups,rows,'bag')
    print(s.status_name(st),s.best_objective_bound,len(groups),flush=True)
    p.with_suffix('.json').write_text(json.dumps(dict(status=s.status_name(st),lower=s.best_objective_bound,groups=groups,maximal=len(maximal),total=len(gs),seconds=s.wall_time,branches=s.num_branches,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('homophone_rounds.py'))}),indent=1))

if __name__=='__main__':main()
