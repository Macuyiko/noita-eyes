import hashlib
import json
from pathlib import Path
import re
import time
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent


def fit(panels,n,windows,name,budget,workers,fixed_chart=None,relative=True):
    started = time.monotonic(); total = 3*n+2
    model = cp_model.CpModel()
    codes = [model.new_int_var(0,total-1,f'code{x}') for x in range(total)]
    cards = [model.new_int_var(0,n,f'card{x}') for x in range(total)]
    faces = [model.new_int_var(0,2,f'face{x}') for x in range(total)]
    aux = [model.new_bool_var(f'aux{x}') for x in range(total)]
    root = [model.new_bool_var(f'root{x}') for x in range(total)]
    model.add_all_different(codes)
    for x in range(total):
        model.add(codes[x] == 3*cards[x]+faces[x])
        model.add(cards[x] == n).only_enforce_if(aux[x])
        model.add(cards[x] != n).only_enforce_if(aux[x].Not())
        model.add(cards[x] == 0).only_enforce_if(root[x])
        model.add(cards[x] != 0).only_enforce_if(root[x].Not())
    if fixed_chart is not None:
        assert sorted(fixed_chart) == list(range(total))
        for c,x in enumerate(fixed_chart):
            model.add(codes[x] == c)
    maximum = 0
    for x in range(total):
        model.add(cards[x] <= maximum+1).only_enforce_if(aux[x].Not())
        value = model.new_int_var(0,n-1,f'normal{x}')
        model.add(value == cards[x]).only_enforce_if(aux[x].Not())
        model.add(value == 0).only_enforce_if(aux[x])
        after = model.new_int_var(0,n-1,f'maximum{x}')
        model.add_max_equality(after,[maximum,value]); maximum = after
    equality = {}
    def same(a,b):
        if a == b:
            return 1
        pair = tuple(sorted((a,b)))
        if pair not in equality:
            flag = model.new_bool_var(f'equal{pair[0]}_{pair[1]}')
            model.add(cards[a] == cards[b]).only_enforce_if(flag)
            model.add(cards[a] != cards[b]).only_enforce_if(flag.Not())
            equality[pair] = flag
        return equality[pair]
    heads = {}
    for panel,row in panels.items():
        head = 0; heads[panel] = []
        for t,x in enumerate(row):
            heads[panel].append(head)
            model.add(cards[x] != head)
            next_head = model.new_int_var(0,n-1,f'head_{panel}_{t}')
            model.add(next_head == head).only_enforce_if(aux[x])
            model.add(next_head == cards[x]).only_enforce_if(aux[x].Not())
            head = next_head
    guards = set()
    for row in panels.values():
        for s in range(len(row)-1):
            interior = set()
            for t in range(s+1,len(row)):
                if t > s+1:
                    interior.add(row[t-1])
                if len(interior) > 2:
                    break
                a,b = sorted((row[s],row[t])); guards.add((a,b,tuple(sorted(interior))))
    for a,b,gap in sorted(guards):
        literals = [aux[a]]+[aux[x].Not() for x in gap]
        if a != b:
            literals.append(same(a,b).Not())
        model.add_bool_or(literals)
    maps = []
    if relative:
        for j,(a,s,e,b,t) in enumerate(windows):
            pairs = list(zip(panels[a][s:e],panels[b][t:t+e-s]))
            mapping = dict(pairs)
            assert all(mapping[x] == y for x,y in pairs) and len(set(mapping.values())) == len(mapping)
            maps.append(mapping)
            q = [model.new_int_var(0,n-1,f'q{j}_{c}') for c in range(n)]
            delta = [model.new_int_var(0,2,f'd{j}_{c}') for c in range(n)]
            model.add_all_different(q)
            for x,y in mapping.items():
                model.add_element(cards[x],q+[n],cards[y])
                shift = model.new_int_var(0,2,f'shift{j}_{x}')
                model.add_element(cards[x],delta+[0],shift)
                model.add_modulo_equality(faces[y],faces[x]+shift,3)
                if x != y:
                    model.add(cards[x] < n); model.add(cards[y] < n)
    ends = {}
    for a,s,e,b,t in windows:
        ends[a] = max(ends.get(a,0),e)
        ends[b] = max(ends.get(b,0),t+e-s)
    rank = {}; plain = {}; offsets = {}
    for panel,end in ends.items():
        row = panels[panel]
        ranks = [model.new_int_var(0,n,f'rank_{panel}_{t}') for t in range(end)]
        after = {end-1:n}
        for s in range(end-2,-2,-1):
            value = model.new_int_var(0,n,f'next_rank_{panel}_{s}')
            model.add(value == after[s+1]).only_enforce_if(aux[row[s+1]])
            model.add(value == ranks[s+1]).only_enforce_if(aux[row[s+1]].Not())
            after[s] = value
        for t,x in enumerate(row[:end]):
            last = model.new_int_var(0,t+1,f'last_{panel}_{t}')
            model.add_max_equality(last,[0,root[x]]+[(s+2)*same(row[s],x) for s in range(t)])
            seen = model.new_bool_var(f'seen_{panel}_{t}')
            model.add(last >= 1).only_enforce_if(seen)
            model.add(last == 0).only_enforce_if(seen.Not())
            previous = model.new_int_var(0,n,f'previous_rank_{panel}_{t}')
            model.add_element(last,[0,after[-1]]+[after[s] for s in range(t)],previous)
            model.add(ranks[t] == previous).only_enforce_if([seen,aux[x].Not()])
            model.add(ranks[t] == cards[x]).only_enforce_if([seen.Not(),aux[x].Not()])
            model.add(ranks[t] >= 1).only_enforce_if(aux[x].Not())
            model.add(ranks[t] < n).only_enforce_if(aux[x].Not())
            model.add(ranks[t] == n).only_enforce_if(aux[x])
            count = sum(same(row[s],x) for s in range(t))
            offset = model.new_int_var(0,2,f'offset_{panel}_{t}')
            model.add_modulo_equality(offset,faces[x]+3*(end+2)-count,3)
            selector = model.new_int_var(0,3*(n-1)+1,f'input_{panel}_{t}')
            model.add(selector == 3*(ranks[t]-1)+offset).only_enforce_if(aux[x].Not())
            model.add(selector == 3*(n-1)+faces[x]).only_enforce_if(aux[x])
            rank[panel,t],plain[panel,t],offsets[panel,t] = ranks[t],selector,offset
    for a,s,e,b,t in windows:
        for k in range(e-s):
            model.add(plain[a,s+k] == plain[b,t+k])
    proto = str(model.proto).encode()
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 715
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-started))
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
    text = ''.join(logs); match = re.search(r'Starting search at ([0-9.]+)s',text)
    result = {'status':solver.status_name(status),'seconds':time.monotonic()-started,
              'native_seconds':solver.wall_time,'budget':budget,'workers':workers,'seed':715,'hints':0,
              'branches':solver.num_branches,'conflicts':solver.num_conflicts,
              'search_start_seconds':float(match[1]) if match else None,
              'variables':len(model.proto.variables),'constraints':len(model.proto.constraints),
              'model_sha256':hashlib.sha256(proto).hexdigest(),
              'log_sha256':hashlib.sha256((HERE/f'{name}.log').read_bytes()).hexdigest(),
              'full_cells':sum(map(len,panels.values())),'modeled_prefix_ends':ends,
              'card_equalities':len(equality),'temporal_guards':len(guards),'relative':relative,'raw_maps':maps}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        inverse = [solver.value(v) for v in codes]
        chart = [inverse.index(code) for code in range(total)]
        key = {'chart':chart,'common_initial':[[c,0] for c in range(n)]}
        result.update(key=key,key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                      prefix_inputs={name:[solver.value(plain[name,t]) for t in range(end)] for name,end in ends.items()},
                      prefix_ranks={name:[solver.value(rank[name,t]) for t in range(end)] for name,end in ends.items()})
    (HERE/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,result['status'],result['seconds'],'search',result['search_start_seconds'],'branches',result['branches'],flush=True)
    return result
