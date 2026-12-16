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


def temporal_guards(panels):
    guards = set()
    for row in panels.values():
        for p in range(1,len(row)-1):
            interior = set()
            for q in range(p+1,len(row)):
                if q > p+1:
                    interior.add(row[q-1])
                if len(interior) > 2:
                    break
                a,b = sorted((row[p],row[q]))
                guards.add((a,b,tuple(sorted(interior))))
    return sorted(guards)


def entry_guards(panels,windows):
    guards = []
    for j,(name,start,end,other,offset) in enumerate(windows):
        def preceding(row,stop):
            found = []
            gap = set()
            for p in range(stop-1,0,-1):
                if len(gap) > 2:
                    break
                found.append((p,row[p],tuple(sorted(gap))))
                gap.add(row[p])
            return found
        for p,a,gap_a in preceding(panels[name],start):
            for q,b,gap_b in preceding(panels[other],offset):
                gap = tuple(sorted(set(gap_a)|set(gap_b)))
                if len(gap) <= 2:
                    guards.append((j,p,q,a,b,gap))
    return guards


def fit(maps,capacities,normal_count,name,budget,workers,panels,cuts=(),windows=(),rank_cuts=()):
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
    for m in maps:
        for x,y in m.items():
            if x != y:
                model.add(values[x] < normal_count)
                model.add(values[y] < normal_count)
    guards = temporal_guards(panels)
    equality = {}
    for a,b,interior in guards:
        literals = []
        if a != b:
            if (a,b) not in equality:
                flag = model.new_bool_var(f'equal_{a}_{b}')
                model.add(values[a] == values[b]).only_enforce_if(flag)
                model.add(values[a] != values[b]).only_enforce_if(flag.Not())
                equality[a,b] = flag
            literals.append(equality[a,b].Not())
        literals.append(membership[-1][a])
        literals.extend(membership[-1][x].Not() for x in interior)
        model.add_bool_or(literals)
    for pattern in cuts:
        literals = []
        for triple in pattern:
            a,b,c = sorted(triple)
            for pair in ((a,b),(a,c)):
                if pair not in equality:
                    flag = model.new_bool_var(f'equal_{pair[0]}_{pair[1]}')
                    model.add(values[pair[0]] == values[pair[1]]).only_enforce_if(flag)
                    model.add(values[pair[0]] != values[pair[1]]).only_enforce_if(flag.Not())
                    equality[pair] = flag
                literals.append(equality[pair].Not())
        model.add_bool_or(literals)
    entries = entry_guards(panels,windows)
    entry_images = {}
    for j,p,q,a,b,gap in entries:
        if (j,a) not in entry_images:
            image = model.new_int_var(0,nclass-1,f'entry_image_{j}_{a}')
            model.add_element(values[a],actions[j],image)
            entry_images[j,a] = image
        conditions = [membership[-1][a].Not(),membership[-1][b].Not()]
        conditions.extend(membership[-1][x] for x in gap)
        model.add(entry_images[j,a] == values[b]).only_enforce_if(conditions)
    for record in rank_cuts:
        literals = []
        for condition in record['cube']:
            if condition[0] == 'aux':
                flag = membership[-1][condition[1]]
            else:
                pair = tuple(condition[1:3])
                if pair not in equality:
                    flag = model.new_bool_var(f'equal_{pair[0]}_{pair[1]}')
                    model.add(values[pair[0]] == values[pair[1]]).only_enforce_if(flag)
                    model.add(values[pair[0]] != values[pair[1]]).only_enforce_if(flag.Not())
                    equality[pair] = flag
                flag = equality[pair]
            literals.append(flag.Not() if condition[-1] else flag)
        model.add_bool_or(literals)
    proto = str(model.proto).encode()
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 708
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-start))
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    logs = []
    with (HERE/f'{name}.log').open('w') as live:
        def log(message):
            logs.append(message); live.write(message); live.flush()
            if 'Starting search at' in message:
                print(name,message.strip(),flush=True)
        solver.log_callback = log
        status = solver.solve(model)
    text = ''.join(logs)
    (HERE/f'{name}.log').write_text(text)
    phase = re.search(r'Starting search at ([0-9.]+)s',text)
    out = {'status':solver.status_name(status),'seconds':time.monotonic()-start,'native_seconds':solver.wall_time,
           'workers':workers,'budget':budget,'seed':708,'hints':0,'components':groups,
           'branches':solver.num_branches,'conflicts':solver.num_conflicts,
           'search_start_seconds':float(phase[1]) if phase else None,
           'variables':len(model.proto.variables),'constraints':len(model.proto.constraints),
           'model_sha256':hashlib.sha256(proto).hexdigest(),'log_sha256':sha(HERE/f'{name}.log'),
           'temporal_guards':len(guards),'endpoint_equalities':len(equality),
           'guards_sha256':hashlib.sha256(json.dumps(guards,separators=(',',':')).encode()).hexdigest(),
           'parity_cuts':len(cuts),'entry_guards':entries,
           'entry_images':len(entry_images),'windows':windows,'rank_cuts':len(rank_cuts)}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        classes = {x:solver.value(v) for x,v in enumerate(values)}
        block_actions = [[solver.value(v) if not isinstance(v,int) else v for v in p] for p in actions]
        blocks,permutations = lift(maps,classes,block_actions,capacities)
        for row in panels.values():
            sequence = [classes[x] for x in row[1:] if classes[x] != normal_count]
            assert all(a != b for a,b in zip(sequence,sequence[1:]))
        assert all(x == y or classes[x] != normal_count for m in maps for x,y in m.items())
        key = {'blocks':blocks,'block_actions':block_actions,'permutations':permutations}
        out.update(key,classes=classes,
                   witness_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest())
    (HERE/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n')
    print(name,out['status'],out['seconds'],'search',out['search_start_seconds'],'branches',out['branches'],flush=True)
    return out


