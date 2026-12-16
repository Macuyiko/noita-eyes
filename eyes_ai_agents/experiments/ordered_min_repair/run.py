import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import time
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/ordered_joint_chart'


def save(name,value):
    (HERE/name).write_text(json.dumps(value,indent=2)+'\n')


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def canonical(part):
    p = []
    for size in part:
        block = list(range(len(p),len(p)+size))
        p += block[1:]+block[:1]
    return p


def score(maps,chart,actions):
    assert len(set(map(tuple,chart.values()))) == len(chart)
    assert all(a != b for a,b in chart.values())
    failures = []
    for j,(m,p) in enumerate(zip(maps,actions,strict=True)):
        assert sorted(p) == list(range(len(p)))
        bad = [[x,y] for x,y in m.items() if [p[v] for v in chart[x]] != chart[y]]
        assert j == 1 or not bad
        failures.append(bad)
    return failures


def fit(maps,labels,n,name,budget,workers):
    start = time.monotonic()
    model = cp_model.CpModel()
    left = {x:model.new_int_var(0,n-1,f'l{x}') for x in labels}
    right = {x:model.new_int_var(0,n-1,f'r{x}') for x in labels}
    codes = []
    for x in labels:
        model.add(left[x] != right[x])
        code = model.new_int_var(0,n*n-1,f'c{x}')
        model.add(code == n*left[x]+right[x])
        codes.append(code)
    model.add_all_different(codes)
    actions = []
    for j in range(3):
        p = [model.new_int_var(0,n-1,f'p{j}_{v}') for v in range(n)]
        model.add_all_different(p)
        actions.append(p)
    parts = [(1,1,1),(1,2),(3,)] if n == 3 else [(1,1,1,1,1,1,3),(1,1,1,1,1,4),(1,1,1,1,2,3),(1,1,1,1,5)]
    tau = [canonical(part) for part in parts]
    kind = model.new_int_var(0,len(tau)-1,'kind')
    p = [model.new_int_var(0,n-1,f's{v}') for v in range(n)]
    model.add_allowed_assignments([kind]+p,[[j]+q for j,q in enumerate(tau)])
    actions.append(p)
    fixed = sorted(x for x,y in maps[3].items() if x == y)
    if fixed:
        model.add(left[fixed[0]] < right[fixed[0]])
    violations = []
    for j,(m,p) in enumerate(zip(maps,actions,strict=True)):
        for x,y in m.items():
            if j != 1:
                model.add_element(left[x],p,left[y])
                model.add_element(right[x],p,right[y])
                continue
            equal = []
            for role,coords in [('l',left),('r',right)]:
                image = model.new_int_var(0,n-1,f'image_{role}_{x}')
                model.add_element(coords[x],p,image)
                same = model.new_bool_var(f'equal_{role}_{x}')
                model.add(image == coords[y]).only_enforce_if(same)
                model.add(image != coords[y]).only_enforce_if(same.Not())
                equal.append(same)
            bad = model.new_bool_var(f'bad_{x}')
            model.add_implication(equal[0].Not(),bad)
            model.add_implication(equal[1].Not(),bad)
            model.add_bool_or([equal[0].Not(),equal[1].Not(),bad.Not()])
            violations.append(bad)
    model.minimize(sum(violations))
    proto = str(model.proto).encode()
    class Incumbents(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()
            self.records = []
        def on_solution_callback(self):
            chart = {x:[self.Value(left[x]),self.Value(right[x])] for x in labels}
            perms = [[self.Value(v) for v in p] for p in actions]
            bad = score(maps,chart,perms)[1]
            assert len(bad) == round(self.ObjectiveValue())
            self.records.append({'seconds':self.WallTime(),'objective':len(bad),'bound':self.BestObjectiveBound(),
                                 'chart':chart,'permutations':perms,'failed_entries':bad})
            print(name,'incumbent',len(bad),'bound',self.BestObjectiveBound(),flush=True)
    callback = Incumbents()
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 695
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-start))
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    solver.log_callback = logs.append
    status = solver.solve(model,callback)
    text = ''.join(logs)
    (HERE/f'{name}.log').write_text(text)
    phase = re.search(r'Starting search at ([0-9.]+)s',text)
    out = {'status':solver.status_name(status),'seconds':time.monotonic()-start,'native_seconds':solver.wall_time,
           'workers':workers,'budget':budget,'seed':695,'hints':0,'branches':solver.num_branches,
           'conflicts':solver.num_conflicts,'search_start_seconds':float(phase[1]) if phase else None,
           'native_bound':solver.best_objective_bound,'incumbents':callback.records,
           'model_sha256':hashlib.sha256(proto).hexdigest(),'variables':len(model.proto.variables),
           'constraints':len(model.proto.constraints),'log_sha256':sha(HERE/f'{name}.log')}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        chart = {x:[solver.value(left[x]),solver.value(right[x])] for x in labels}
        perms = [[solver.value(v) for v in p] for p in actions]
        bad = score(maps,chart,perms)[1]
        assert len(bad) == round(solver.objective_value)
        key = {'chart':chart,'permutations':perms}
        out.update(key,objective=len(bad),failed_entries=bad,
                   witness_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest())
    save(f'{name}.json',out)
    print(name,out['status'],'objective',out.get('objective'),'bound',out['native_bound'],out['seconds'],flush=True)
    return out


def preflight():
    rng = random.Random(695)
    pairs = list(itertools.permutations(range(3),2))
    perms = list(itertools.permutations(range(3)))
    cases = []
    for j in range(8):
        chart = rng.sample(pairs,6)
        index = {p:k for k,p in enumerate(chart)}
        actions = [rng.choice(perms) for _ in range(4)]
        maps = [{x:index[p[a],p[b]] for x,(a,b) in enumerate(chart)} for p in actions]
        if j >= 4:
            maps[1] = {x:(1 if y == 0 else 0 if y == 1 else y) for x,y in maps[1].items()}
        minimum = 7
        for candidate in itertools.permutations(pairs):
            inv = {p:k for k,p in enumerate(candidate)}
            induced = [tuple(inv[p[a],p[b]] for a,b in candidate) for p in perms]
            if not all(tuple(maps[k][x] for x in range(6)) in induced for k in (0,2,3)):
                continue
            minimum = min(minimum,min(sum(p[x] != maps[1][x] for x in range(6)) for p in induced))
        assert minimum <= 6 and (minimum == 0) == (j < 4)
        cases.append({'maps':maps,'minimum':minimum})
    save('tiny_sources.json',cases)
    return cases


def main():
    start = time.monotonic()
    tiny = preflight()
    gate = True
    for j,c in enumerate(tiny):
        f = fit(c['maps'],list(range(6)),3,f'tiny_{j}',10,1)
        c['fit'] = f
        gate &= f['status'] == 'OPTIMAL' and f.get('objective') == c['minimum']
        if not gate:
            break
    sources = json.loads((OLD/'sources.json').read_text())
    controls = []
    integer = lambda maps:[{int(k):v for k,v in m.items()} for m in maps]
    if gate:
        for j,s in enumerate(sources):
            f = fit(integer(s['maps']),list(range(68)),9,f'source_{j}',600,16)
            controls.append(f)
            gate &= f['status'] == 'OPTIMAL' and f.get('objective') == 0
            if not gate:
                break
    old = json.loads((OLD/'result.json').read_text())
    target = fit(integer(old['actual_maps']),old['actual_labels'],9,'actual',600,16) if gate else None
    if target and 'failed_entries' in target:
        failed = {tuple(pair) for pair in target['failed_entries']}
        rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
        target['failed_aligned_positions'] = [[p,59+p-58] for p in range(58,90)
                                             if (rows['E4'][p],rows['E5'][59+p-58]) in failed]
    result = {'tiny':tiny,'controls':controls,'target_admitted':gate,'actual':target,
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p)
                        for p in (ROOT/'data/corpus.json',OLD/'result.json',OLD/'sources.json',
                                  HERE/'PLAN.md',HERE/'run.py',HERE/'tiny_sources.json')}}
    save('result.json',result)


if __name__ == '__main__':
    main()
