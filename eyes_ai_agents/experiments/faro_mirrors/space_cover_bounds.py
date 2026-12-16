"""Independent branch-and-bound on the two word-length thresholds."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from ortools.sat.python import cp_model
from fixed_marker_sources import source


def optimize(job):
    start,cap = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    masks = sorted({frozenset(r[i:i+cap+1]) for r in rows for i in range(len(r)-cap)},
                   key=lambda a:(len(a),sorted(a)))
    model = cp_model.CpModel()
    pool = [model.new_bool_var(f'eye_{c}') for c in range(83)]
    necessary = []
    for window in masks:
        if not any(w<=window for w in necessary):
            necessary.append(window)
            model.add_bool_or([pool[c] for c in sorted(window)])
    model.minimize(sum(pool))
    sat = cp_model.CpSolver()
    sat.parameters.num_search_workers = 8
    sat.parameters.max_time_in_seconds = 60
    status = sat.solve(model)
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    found = {c for c in range(83) if sat.value(pool[c])}
    assert all(found.intersection(w) for w in masks)
    out = dict(status=sat.status_name(status),lower=sat.best_objective_bound,pool=sorted(found),
               branches=sat.num_branches,seconds=sat.wall_time)
    print(start,cap,out,flush=True)
    return f'{start}/{cap}',out


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(optimize,[(1,15),(1,20),(0,15),(0,20)]))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end and raw1:end; previously examined',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
