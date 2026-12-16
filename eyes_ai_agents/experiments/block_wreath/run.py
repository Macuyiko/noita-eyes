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


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def components(maps,total):
    graph = {x:set() for x in range(total)}
    for m in maps:
        for x,y in m.items():
            graph[x].add(y); graph[y].add(x)
    remaining,groups = set(graph),[]
    while remaining:
        group,queue = {min(remaining)},[min(remaining)]
        while queue:
            for x in graph[queue.pop()]-group:
                group.add(x); queue.append(x)
        groups.append(sorted(group)); remaining -= group
    return sorted(groups,key=lambda g:(-len(g),g))


def lift(maps,classes,block_actions,capacities):
    blocks = [[x for x in sorted(classes) if classes[x] == b] for b in range(len(capacities))]
    assert list(map(len,blocks)) == capacities
    permutations = []
    for m,q in zip(maps,block_actions,strict=True):
        p = [-1]*len(classes)
        for b,block in enumerate(blocks):
            target = blocks[q[b]]
            known = {x:m[x] for x in block if x in m}
            assert len(set(known.values())) == len(known) and set(known.values()) <= set(target)
            for x,y in known.items():
                p[x] = y
            unused_source = [x for x in block if x not in known]
            unused_target = [y for y in target if y not in known.values()]
            for x,y in zip(unused_source,unused_target,strict=True):
                p[x] = y
        assert sorted(p) == list(range(len(classes))) and all(p[x] == y for x,y in m.items())
        permutations.append(p)
    return blocks,permutations


def fit(maps,capacities,normal_count,name,budget,workers):
    start = time.monotonic()
    total,nclass = sum(capacities),len(capacities)
    groups = components(maps,total)
    main = groups[0]
    model = cp_model.CpModel()
    values = [model.new_int_var(0,nclass-1,f'b{x}') for x in range(total)]
    if normal_count < nclass and len(main) > capacities[-1]:
        for x in main:
            model.add(values[x] < normal_count)
    membership = []
    for b,size in enumerate(capacities):
        flags = [model.new_bool_var(f'in{x}_{b}') for x in range(total)]
        for x,flag in enumerate(flags):
            model.add(values[x] == b).only_enforce_if(flag)
            model.add(values[x] != b).only_enforce_if(flag.Not())
        model.add(sum(flags) == size)
        membership.append(flags)
    # Name large blocks by first occurrence in the connected normal component.
    model.add(values[main[0]] == 0)
    maximum = values[main[0]]
    for j,x in enumerate(main[1:],1):
        model.add(values[x] <= maximum+1)
        new = model.new_int_var(0,normal_count-1,f'max{j}')
        model.add_max_equality(new,[maximum,values[x]])
        maximum = new
    actions = []
    for j,m in enumerate(maps):
        p = [model.new_int_var(0,normal_count-1,f'p{j}_{k}') for k in range(normal_count)]
        model.add_all_different(p)
        if normal_count < nclass:
            p = p+[normal_count]
        for x,y in m.items():
            model.add_element(values[x],p,values[y])
        actions.append(p)
    proto = str(model.proto).encode()
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 697
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-start))
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    solver.log_callback = logs.append
    status = solver.solve(model)
    text = ''.join(logs)
    (HERE/f'{name}.log').write_text(text)
    phase = re.search(r'Starting search at ([0-9.]+)s',text)
    out = {'status':solver.status_name(status),'seconds':time.monotonic()-start,'native_seconds':solver.wall_time,
           'workers':workers,'budget':budget,'seed':697,'hints':0,'components':groups,
           'branches':solver.num_branches,'conflicts':solver.num_conflicts,
           'search_start_seconds':float(phase[1]) if phase else None,
           'variables':len(model.proto.variables),'constraints':len(model.proto.constraints),
           'model_sha256':hashlib.sha256(proto).hexdigest(),'log_sha256':sha(HERE/f'{name}.log')}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        classes = {x:solver.value(v) for x,v in enumerate(values)}
        block_actions = [[solver.value(v) if not isinstance(v,int) else v for v in p] for p in actions]
        blocks,permutations = lift(maps,classes,block_actions,capacities)
        key = {'blocks':blocks,'block_actions':block_actions,'permutations':permutations}
        out.update(key,classes=classes,
                   witness_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest())
    (HERE/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n')
    print(name,out['status'],out['seconds'],'search',out['search_start_seconds'],'branches',out['branches'],flush=True)
    return out


def plant(seed):
    rng = random.Random(seed)
    chart = rng.sample(range(83),83)
    inverse = {slot:x for x,slot in enumerate(chart)}
    actions = []
    for j in range(4):
        row = rng.sample(range(9),9) if j < 3 else [0,1,2,3,4,5,7,8,6]
        inner = [rng.sample(range(9),9) for _ in range(9)] if j < 3 else [list(range(9)) for _ in range(9)]
        if j == 3:
            inner[0] = [1,2,0,3,4,5,6,7,8]
        aux = rng.sample(range(2),2) if j < 3 else [0,1]
        p = [9*row[b]+inner[b][c] for b in range(9) for c in range(9)]+[81+x for x in aux]
        actions.append(p)
    full = [{x:inverse[p[slot]] for x,slot in enumerate(chart)} for p in actions]
    maps = [{x:m[x] for x in rng.sample(range(83),size)} for m,size in zip(full[:3],(26,29,27))]
    m = full[3]
    fixed = rng.sample([x for x in range(83) if chart[x] < 81 and m[x] == x],8)
    fixed += [inverse[81],inverse[82]]
    first = next(x for x in rng.sample(range(83),83) if len({x,m[x],m[m[x]]}) == 3)
    chain = {first,m[first],m[m[first]]}
    other = next(x for x in rng.sample(range(83),83) if m[x] != x and x not in chain and m[x] not in chain)
    maps.append({**{x:x for x in fixed},first:m[first],m[first]:m[m[first]],other:m[other]})
    return {'seed':seed,'chart':chart,'actions':actions,'maps':maps}


def tiny():
    rng = random.Random(697)
    partitions = []
    for group in itertools.combinations(range(1,6),2):
        first = {0,*group}
        partitions.append([first,set(range(6))-first])
    out = []
    for j in range(8):
        if j < 4:
            labels = rng.sample(range(6),6)
            index = {label:k for k,label in enumerate(labels)}
            maps = []
            for _ in range(2):
                row = rng.sample(range(2),2)
                inner = [rng.sample(range(3),3) for _ in range(2)]
                p = [3*row[b]+inner[b][c] for b in range(2) for c in range(3)]
                maps.append({labels[x]:labels[p[x]] for x in range(6)})
        else:
            labels = rng.sample(range(6),6)
            cycle = {labels[x]:labels[(x+1)%6] for x in range(6)}
            swap = {x:x for x in range(6)}
            swap[labels[0]],swap[labels[1]] = labels[1],labels[0]
            maps = [cycle,swap]
        feasible = sum(all(all({m[x] for x in block} in blocks for block in blocks) for m in maps) for blocks in partitions)
        assert (feasible > 0) == (j < 4)
        out.append({'maps':maps,'feasible_partitions':feasible})
    return out


def actual():
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    maps = []
    for a,s,e,b,t in WINDOWS:
        pairs = list(zip(rows[a][s:e],rows[b][t:t+e-s]))
        m = dict(pairs)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in pairs)
        maps.append(m)
    return maps


def main():
    start = time.monotonic()
    sources = [plant(697000),plant(697001)]
    small = tiny()
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    (HERE/'tiny_sources.json').write_text(json.dumps(small,indent=2)+'\n')
    gate = True
    for j,c in enumerate(small):
        f = fit(c['maps'],[3,3],2,f'tiny_{j}',10,1)
        c['fit'] = f
        assert (f['status'] in ('OPTIMAL','FEASIBLE')) == (c['feasible_partitions'] > 0)
        assert f['status'] != 'UNKNOWN'
    controls = []
    for j,s in enumerate(sources):
        f = fit(s['maps'],[9]*9+[2],9,f'source_{j}',120,16)
        controls.append(f)
        gate &= f['status'] in ('OPTIMAL','FEASIBLE')
        if not gate:
            break
    maps = actual()
    target = fit(maps,[9]*9+[2],9,'actual',120,16) if gate else None
    result = {'tiny':small,'controls':controls,'target_admitted':gate,'actual_maps':maps,'actual':target,
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p)
                        for p in (ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'sources.json',HERE/'tiny_sources.json')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
