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


def classes(maps, labels):
    pairs = list(itertools.combinations(sorted(labels),2))
    parent = {p:p for p in pairs}
    def root(p):
        while p != parent[p]:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p
    for m in maps:
        for x,u in itertools.combinations(sorted(m),2):
            a,b = root((x,u)),root(tuple(sorted((m[x],m[u]))))
            if a != b:
                parent[max(a,b)] = min(a,b)
    groups = {}
    for p in pairs:
        groups.setdefault(root(p),[]).append(p)
    valid, invalid = [], []
    for group in groups.values():
        endpoints = [v for edge in group for v in edge]
        (valid if len(endpoints) == len(set(endpoints)) else invalid).append(group)
    return valid, invalid


def fit(maps, labels, outside, name, budget):
    start = time.monotonic()
    good,bad = classes(maps,labels)
    incidence = {v:[] for v in labels}
    for j,group in enumerate(good):
        for edge in group:
            for v in edge:
                incidence[v].append(j)
    forced = sorted(v for v,groups in incidence.items() if not groups)
    result = {'good':good,'bad':bad,'forced_unmatched':forced,'budget':budget,'workers':16,'seed':691}
    if len(forced) > outside:
        result.update(status='EXCLUDED_FORCED_UNMATCHED',selected=[],seconds=time.monotonic()-start)
        return result
    model = cp_model.CpModel()
    variables = [model.new_bool_var(f'c{j}') for j in range(len(good))]
    for group_ids in incidence.values():
        model.add(sum(variables[j] for j in group_ids) <= 1)
    model.add(sum(2*len(group)*variables[j] for j,group in enumerate(good)) >= len(labels)-outside)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.random_seed = 691
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-start))
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    solver.log_callback = logs.append
    status = solver.solve(model)
    text = ''.join(logs)
    (HERE/f'{name}.log').write_text(text)
    selected = [j for j,v in enumerate(variables) if solver.value(v)] if status in (cp_model.FEASIBLE,cp_model.OPTIMAL) else []
    edges = [e for j in selected for e in good[j]]
    assert not selected or len({v for e in edges for v in e}) == len(edges)*2 >= len(labels)-outside
    phase = re.search(r'Starting search at ([0-9.]+)s',text)
    result.update(status=solver.status_name(status),selected=selected,seconds=time.monotonic()-start,
                  native_seconds=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts,
                  search_start_seconds=float(phase[1]) if phase else None,
                  log_sha256=hashlib.sha256((HERE/f'{name}.log').read_bytes()).hexdigest())
    return result


def matchings(labels):
    if not labels:
        yield []
        return
    x = labels[0]
    for y in labels[1:]:
        rest = [v for v in labels if v not in (x,y)]
        for tail in matchings(rest):
            yield [(x,y)]+tail


def tiny():
    rng = random.Random(691)
    decisions = []
    for case in range(64):
        maps = []
        for _ in range(2):
            p = rng.sample(range(6),6)
            maps.append({x:p[x] for x in rng.sample(range(6),rng.randrange(3,7))})
        good,bad = classes(maps,range(6))
        byclass = [set(g) for g in good+bad]
        old,new = [],[]
        for edges in matchings(list(range(6))):
            r = dict(edges+[(y,x) for x,y in edges])
            expected = all((r[x] == u) == (r[y] == v)
                           for m in maps for x,y in m.items() for u,v in m.items())
            chosen = set(edges)
            encoded = all(not (chosen & g) or g <= chosen for g in byclass)
            assert expected == encoded
            old.append(expected)
            new.append(encoded)
        decisions.append(sum(old))
    return {'cases':64,'matchings_per_case':15,'compatible_counts':decisions}


def plant(seed):
    rng = random.Random(seed)
    pairs = list(itertools.permutations(range(9),2))
    shuffled = rng.sample(pairs,72)
    index = {pair:j for j,pair in enumerate(shuffled)}
    truth = [index[b,a] for a,b in shuffled]
    maps = []
    for size in (26,29,27,13):
        p = rng.sample(range(9),9)
        full = {x:index[p[a],p[b]] for x,(a,b) in enumerate(shuffled)}
        domain = rng.sample([x for x in range(68) if full[x] < 68],size)
        maps.append({x:full[x] for x in domain})
    return {'seed':seed,'maps':maps,'truth':truth}


def actual():
    rows = json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values())) == 1036
    maps = []
    for a,start,end,b,other in WINDOWS:
        edges = list(zip(rows[a][start:end],rows[b][other:other+end-start]))
        m = dict(edges)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in edges)
        maps.append(m)
    graph = {x:set() for x in range(83)}
    for m in maps:
        for x,y in m.items():
            graph[x].add(y)
            graph[y].add(x)
    components, todo = [],set(graph)
    while todo:
        reached,queue = {min(todo)},[min(todo)]
        while queue:
            for v in graph[queue.pop()] - reached:
                reached.add(v)
                queue.append(v)
        components.append(sorted(reached))
        todo -= reached
    labels = max(components,key=len)
    assert len(labels) == 68
    return [{x:y for x,y in m.items() if x in labels} for m in maps],labels


def main():
    start = time.monotonic()
    sources = [plant(seed) for seed in range(691000,691016)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    calibration = tiny()
    negative = {x:(x+1)%5 if x < 5 else x for x in range(68)}
    neg = fit([negative],range(68),4,'negative',10)
    assert neg['status'] == 'EXCLUDED_FORCED_UNMATCHED' and len(neg['forced_unmatched']) == 5
    controls = []
    for j,s in enumerate(sources):
        f = fit(s['maps'],range(68),4,f'control_{j:02}',10)
        controls.append(f)
        print('control',j,f['status'],f.get('branches'),flush=True)
        if f['status'] not in ('OPTIMAL','FEASIBLE'):
            break
    admitted = len(controls) == 16 and all(c['status'] in ('OPTIMAL','FEASIBLE') for c in controls)
    maps,labels = actual()
    target = fit(maps,labels,4,'actual',30) if admitted else None
    result = {'tiny':calibration,'negative':neg,'controls':controls,'target_admitted':admitted,
              'actual_maps':maps,'actual_labels':labels,'actual':target,'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'sources.json')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    if target:
        print('ACTUAL',target['status'],'forced',len(target['forced_unmatched']),
              'classes',len(target['good']),len(target['bad']),'selected',len(target['selected']),flush=True)


if __name__ == '__main__':
    main()
