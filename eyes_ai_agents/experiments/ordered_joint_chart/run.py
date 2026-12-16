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
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
TYPES = [(1,1,1,1,1,1,3),(1,1,1,1,1,4),(1,1,1,1,2,3),(1,1,1,1,5)]


def permutation(part):
    p, offset = [],0
    for size in part:
        p.extend(offset+(k+1)%size for k in range(size))
        offset += size
    return p


def replay(maps, chart, actions):
    assert len(set(map(tuple,chart.values()))) == len(chart)
    n = len(actions[0])
    assert all(0 <= a < n and 0 <= b < n and a != b for a,b in chart.values())
    for m,p in zip(maps,actions,strict=True):
        assert sorted(p) == list(range(n))
        for x,y in m.items():
            assert [p[v] for v in chart[x]] == list(chart[y])


def fit(maps, labels, n, stutters, name, budget, workers):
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
    for j in range(len(maps)-1):
        p = [model.new_int_var(0,n-1,f'p{j}_{k}') for k in range(n)]
        model.add_all_different(p)
        actions.append(p)
    kind = model.new_int_var(0,len(stutters)-1,'stutter_type')
    p = [model.new_int_var(0,n-1,f's{k}') for k in range(n)]
    model.add_allowed_assignments([kind]+p,[[j]+q for j,q in enumerate(stutters)])
    actions.append(p)
    fixed = sorted(x for x,y in maps[-1].items() if x == y)
    if fixed:
        model.add(left[fixed[0]] < right[fixed[0]])
    for m,p in zip(maps,actions):
        for x,y in m.items():
            model.add_element(left[x],p,left[y])
            model.add_element(right[x],p,right[y])
    proto = str(model.proto).encode('utf-8')
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 692
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-start))
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    solver.log_callback = logs.append
    status = solver.solve(model)
    log = ''.join(logs)
    (HERE/f'{name}.log').write_text(log)
    phase = re.search(r'Starting search at ([0-9.]+)s',log)
    out = {'status':solver.status_name(status),'seconds':time.monotonic()-start,
           'native_seconds':solver.wall_time,'branches':solver.num_branches,
           'conflicts':solver.num_conflicts,'search_start_seconds':float(phase[1]) if phase else None,
           'workers':workers,'seed':692,'budget':budget,'hints':0,
           'variables':len(model.proto.variables),'constraints':len(model.proto.constraints),
           'model_sha256':hashlib.sha256(proto).hexdigest(),
           'log_sha256':hashlib.sha256((HERE/f'{name}.log').read_bytes()).hexdigest()}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        chart = {x:[solver.value(left[x]),solver.value(right[x])] for x in labels}
        permutations = [[solver.value(v) for v in p] for p in actions]
        replay(maps,chart,permutations)
        out.update(chart=chart,permutations=permutations,stutter_type=solver.value(kind))
    (HERE/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n')
    print(name,out['status'],out['seconds'],'branches',out['branches'],
          'search',out['search_start_seconds'],flush=True)
    return out


def plant(seed):
    rng = random.Random(seed)
    chart = rng.sample(list(itertools.permutations(range(9),2)),72)
    inverse = {pair:x for x,pair in enumerate(chart)}
    actions = [rng.sample(range(9),9) for _ in range(3)] + [permutation(TYPES[seed%4])]
    full = [{x:inverse[p[a],p[b]] for x,(a,b) in enumerate(chart)} for p in actions]
    maps = []
    for m,size in zip(full[:3],(26,28,27)):
        maps.append({x:m[x] for x in rng.sample([x for x in range(68) if m[x] < 68],size)})
    stutter = full[-1]
    fixed = rng.sample([x for x in range(68) if stutter[x] == x],8)
    first = next(x for x in rng.sample(range(68),68)
                 if stutter[x] < 68 and stutter[stutter[x]] < 68
                 and len({x,stutter[x],stutter[stutter[x]]}) == 3)
    second,third = stutter[first],stutter[stutter[first]]
    other = next(x for x in rng.sample(range(68),68) if stutter[x] < 68 and stutter[x] != x
                 and x not in (first,second,third) and stutter[x] not in (first,second,third))
    maps.append({**{x:x for x in fixed},first:second,second:third,other:stutter[other]})
    replay(maps,dict(enumerate(chart[:68])),actions)
    return {'seed':seed,'chart':chart,'permutations':actions,'maps':maps}


def tiny():
    rng = random.Random(692)
    pairs = list(itertools.permutations(range(3),2))
    perms = list(itertools.permutations(range(3)))
    sources = []
    for j in range(8):
        chart = rng.sample(pairs,6)
        inverse = {p:k for k,p in enumerate(chart)}
        actions = [rng.choice(perms) for _ in range(2)]
        maps = [{x:inverse[p[a],p[b]] for x,(a,b) in enumerate(chart)} for p in actions]
        if j >= 4:
            maps[-1] = dict(enumerate([1,0,2,3,4,5]))
        count = 0
        for assignment in itertools.permutations(pairs):
            if all(any(all(tuple(p[v] for v in assignment[x]) == assignment[y] for x,y in m.items())
                       for p in perms) for m in maps):
                count += 1
        expected = j < 4
        assert (count > 0) == expected
        result = fit(maps,range(6),3,[permutation((1,1,1)),permutation((1,2)),permutation((3,))],
                     f'tiny_{j}',10,1)
        assert (result['status'] in ('OPTIMAL','FEASIBLE')) == expected
        assert result['status'] != 'UNKNOWN'
        sources.append({'maps':maps,'compatible_charts':count,'fit':result})
    return sources


def actual():
    rows = json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values())) == 1036
    maps = [dict(zip(rows[a][s:e],rows[b][t:t+e-s])) for a,s,e,b,t in WINDOWS]
    graph = {x:set() for x in range(83)}
    for m in maps:
        for x,y in m.items():
            graph[x].add(y)
            graph[y].add(x)
    components,todo = [],set(graph)
    while todo:
        c,q = {min(todo)},[min(todo)]
        while q:
            for x in graph[q.pop()] - c:
                c.add(x)
                q.append(x)
        components.append(sorted(c))
        todo -= c
    labels = max(components,key=len)
    assert len(labels) == 68
    return [{x:y for x,y in m.items() if x in labels} for m in maps],labels


def main():
    start = time.monotonic()
    sources = [plant(692000),plant(692001)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    small = tiny()
    controls = []
    stutters = [permutation(part) for part in TYPES]
    for j,source in enumerate(sources):
        result = fit(source['maps'],range(68),9,stutters,f'source_{j}',120,16)
        controls.append(result)
        if result['status'] not in ('OPTIMAL','FEASIBLE'):
            break
    admitted = len(controls) == 2 and all(c['status'] in ('OPTIMAL','FEASIBLE') for c in controls)
    maps,labels = actual()
    target = fit(maps,labels,9,stutters,'actual',240,16) if admitted else None
    result = {'tiny':small,'controls':controls,'target_admitted':admitted,'actual':target,
              'actual_maps':maps,'actual_labels':labels,'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'sources.json')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
