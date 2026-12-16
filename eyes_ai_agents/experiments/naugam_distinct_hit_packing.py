"""Upper bound repeated heads using a different passive mover per selected gap hit."""
import hashlib
import json
from pathlib import Path
from ortools.sat.python import cp_model

here = Path(__file__).parent
source = here.parent/'data/corpus.json'
prior = here/'naugam_return_capacity.json'
motion = here/'naugam_exact_gap_motion.json'


def bound(row, gaps, rate):
    model = cp_model.CpModel()
    slots = [[] for _ in row]
    keep = []
    free = 0
    for i,j,u in gaps:
        cost = (1+(j-i)*rate)%83
        if cost == 0:
            free += 1
        elif cost <= u:
            chosen = model.new_bool_var('chosen')
            keep.append(chosen)
            movers = {}
            for t in range(i+1,j):
                used = model.new_bool_var('hit')
                slots[t].append(used)
                movers.setdefault(row[t],[]).append(used)
            for group in movers.values():
                model.add_at_most_one(group)
            model.add(sum(x for group in movers.values() for x in group)==cost*chosen)
    for group in slots:
        model.add_at_most_one(group)
    model.maximize(sum(keep))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = 30
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = []
    solver.log_callback = log.append
    status = solver.solve(model)
    assert status == cp_model.OPTIMAL
    return dict(bound=free+round(solver.objective_value),branches=solver.num_branches,
                conflicts=solver.num_conflicts,log='\n'.join(log))


if __name__ == '__main__':
    rows = json.loads(source.read_bytes())['full']
    bounds = json.loads(motion.read_bytes())['bounds']
    old = json.loads(prior.read_bytes())['rates']
    ranked = sorted(((sum(v.values()),int(r)) for r,v in old.items()),reverse=True)
    best = 0
    solved = {}
    logs = []
    for upper,rate in ranked:
        if upper <= best:
            break
        result = {}
        for n,row in rows.items():
            out = bound(row,[(i,j,u) for panel,i,j,u in bounds if panel==n],rate)
            logs.append(out.pop('log'))
            result[n] = out
        total = sum(v['bound'] for v in result.values())
        print(rate,upper,total,flush=True)
        solved[rate] = result
        best = max(best,total)
    import gzip
    with gzip.open(Path(__file__).with_suffix('.log.gz'),'wt',encoding='utf8') as f:
        f.write('\n'.join(logs))
    paths = (source,prior,motion,Path(__file__))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(ceiling=best,solved=solved,
        coordinates='All consecutive return gaps on nine raw0 panels. Old bounds dominate all unexpanded rates.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
