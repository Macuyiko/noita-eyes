import hashlib
import json
from pathlib import Path
import re
import time
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fit(maps,labels,bounds,n,name,budget=120,workers=16):
    start = time.monotonic()
    model = cp_model.CpModel()
    coords = [{x:model.new_int_var(0,n-1,f'{axis}_{x}') for x in labels} for axis in (0,1)]
    codes = []
    for x in labels:
        code = model.new_int_var(0,n*n-1,f'code{x}')
        model.add(code == n*coords[0][x]+coords[1][x])
        codes.append(code)
    model.add_all_different(codes)
    for axis,values in enumerate(coords):
        first = labels[0]
        model.add(values[first] == 0)
        maximum = values[first]
        for k,x in enumerate(labels[1:],1):
            model.add(values[x] <= maximum+1)
            new = model.new_int_var(0,n-1,f'max{axis}_{k}')
            model.add_max_equality(new,[maximum,values[x]])
            maximum = new
    for x,y,minimum in bounds:
        if minimum > n:
            model.add(coords[0][x] != coords[0][y])
            model.add(coords[1][x] != coords[1][y])
    actions = []
    for j,m in enumerate(maps):
        action = []
        for axis in (0,1):
            p = [model.new_int_var(0,n-1,f'p{j}_{axis}_{v}') for v in range(n)]
            model.add_all_different(p)
            for x,y in m.items():
                model.add_element(coords[axis][x],p,coords[axis][y])
            action.append(p)
        actions.append(action)
    proto = str(model.proto).encode()
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 696
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-start))
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    solver.log_callback = logs.append
    status = solver.solve(model)
    text = ''.join(logs)
    (HERE/f'{name}.log').write_text(text)
    phase = re.search(r'Starting search at ([0-9.]+)s',text)
    out = {'status':solver.status_name(status),'seconds':time.monotonic()-start,
           'native_seconds':solver.wall_time,'workers':workers,'budget':budget,'seed':696,'hints':0,
           'branches':solver.num_branches,'conflicts':solver.num_conflicts,
           'search_start_seconds':float(phase[1]) if phase else None,
           'variables':len(model.proto.variables),'constraints':len(model.proto.constraints),
           'model_sha256':hashlib.sha256(proto).hexdigest(),'log_sha256':sha(HERE/f'{name}.log')}
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        chart = {x:[solver.value(coords[0][x]),solver.value(coords[1][x])] for x in labels}
        permutations = [[[solver.value(v) for v in p] for p in action] for action in actions]
        assert len(set(map(tuple,chart.values()))) == len(chart)
        for m,(r,c) in zip(maps,permutations,strict=True):
            assert sorted(r) == sorted(c) == list(range(n))
            assert all(chart[y] == [r[chart[x][0]],c[chart[x][1]]] for x,y in m.items())
        key = {'chart':chart,'permutations':permutations}
        out.update(key,witness_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest())
    (HERE/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n')
    print(name,out['status'],out['seconds'],'branches',out['branches'],'search',out['search_start_seconds'],flush=True)
    return out


def main():
    start = time.monotonic()
    screen = json.loads((HERE/'screen.json').read_text())
    for name,h in screen['hashes'].items():
        assert sha(ROOT/name) == h
    assert screen['actual']['search']['clique'] is None
    sources = json.loads((HERE/'sources.json').read_text())
    integer = lambda maps:[{int(k):v for k,v in m.items()} for m in maps]
    tiny = []
    for j,c in enumerate(screen['tiny'][:2]):
        tiny.append(fit(integer(c['maps']),list(range(9)),[],3,f'tiny_fit_{j}',10,1))
        assert tiny[-1]['status'] in ('OPTIMAL','FEASIBLE')
    controls = []
    for j,source in enumerate(sources[:2]):
        f = fit(integer(source['maps']),list(range(68)),screen['controls'][j]['bounds'],9,f'source_fit_{j}')
        controls.append(f)
        if f['status'] not in ('OPTIMAL','FEASIBLE'):
            break
    admitted = len(controls) == 2 and all(f['status'] in ('OPTIMAL','FEASIBLE') for f in controls)
    actual = screen['actual']
    target = fit(integer(actual['maps']),actual['labels'],actual['bounds'],9,'actual_fit') if admitted else None
    out = {'tiny':tiny,'controls':controls,'target_admitted':admitted,'actual':target,
           'seconds':time.monotonic()-start,
           'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p)
                     for p in (ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'screen.json',HERE/'sources.json',Path(__file__))}}
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
