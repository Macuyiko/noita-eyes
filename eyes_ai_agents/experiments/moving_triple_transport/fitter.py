import hashlib
import itertools
import json
from pathlib import Path
import re
import time
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent


def geometry(n):
    positions = list(itertools.combinations(range(n),3))
    first = tuple(range(3)); reverse = set()
    for p in positions[1:]:
        order = list(p)+[i for i in range(n) if i not in p]
        reverse.add(tuple(sorted(order.index(i) for i in first)))
    inputs = [p for p in positions if p != first and p not in reverse]
    return positions,inputs


def fit(panels,n,windows,name,budget,workers,fixed_board=None):
    start = time.monotonic(); positions,inputs = geometry(n); total = len(positions)-1
    masks = [sum(1<<c for c in p) for p in positions]
    allowed_masks = sorted(sum(1<<p for p in command) for command in inputs)
    power_values = [1<<c for c in range(n)]
    model = cp_model.CpModel()
    addresses = [model.new_int_var_from_domain(cp_model.Domain.from_values(masks[1:]),f'key_{c}') for c in range(total)]
    model.add_all_different(addresses)
    if fixed_board is not None:
        assert sorted(fixed_board) == list(range(-1,total)) and fixed_board[0] == -1
        for c in range(total):
            model.add(addresses[c] == masks[fixed_board.index(c)])
    # Shared variables encode exactly the registered input equalities.
    parent = {(panel,t):(panel,t) for panel,row in panels.items() for t in range(len(row))}
    def root(point):
        while parent[point] != point:
            point = parent[point]
        return point
    for a,s,e,b,t in windows:
        for k in range(e-s):
            x,y = root((a,s+k)),root((b,t+k))
            if x != y:
                parent[max(x,y)] = min(x,y)
    selection = {}; commands = {}
    for group in sorted({root(point) for point in parent}):
        bits = [model.new_bool_var(f'input_bit_{group[0]}_{group[1]}_{i}') for i in range(n)]
        command = model.new_int_var_from_domain(cp_model.Domain.from_values(allowed_masks),f'input_mask_{group[0]}_{group[1]}')
        model.add(command == sum((1<<i)*bits[i] for i in range(n)))
        model.add(sum(bits) == 3)
        selection[group],commands[group] = bits,command
    q = [masks[0]]+addresses
    plain = {}; blanks = {}; last_rows = {}; heads = {}; transport = {}
    for panel,row in panels.items():
        head = list(range(n)); previous = {}; last_rows[panel] = []
        location = list(range(1,total+1)); blank_token = 0; transport[panel] = []
        for t,cipher in enumerate(row):
            old_powers = []
            for i,value in enumerate(head):
                if isinstance(value,int):
                    old_powers.append(1<<value)
                else:
                    power = model.new_int_var_from_domain(cp_model.Domain.from_values(power_values),f'power_{panel}_{t}_{i}')
                    model.add_element(value,power_values,power); old_powers.append(power)
            destination_token = location[cipher]
            transport[panel].append([blank_token,destination_token])
            blank = q[blank_token]
            model.add(blank == sum(old_powers[:3])); blanks[panel,t] = blank
            prior = previous.get(cipher)
            last_rows[panel].append(prior)
            target = q[destination_token]
            group = root((panel,t))
            selected,command = selection[group],commands[group]
            plain[panel,t] = command
            pieces = []
            after = [model.new_int_var(0,n-1,f'head_{panel}_{t+1}_{i}') for i in range(n)]
            model.add_all_different(after)
            for i in range(n):
                piece = model.new_int_var(0,1<<(n-1),f'piece_{panel}_{t}_{i}')
                model.add(piece == old_powers[i]).only_enforce_if(selected[i])
                model.add(piece == 0).only_enforce_if(selected[i].Not()); pieces.append(piece)
                prefix = sum(selected[:i])
                possible = set(range(max(0,3-(n-i)),min(2,i)+1))
                possible.update(range(max(3,i),min(n-1,3+i)+1))
                destination = model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(possible)),f'dest_{panel}_{t}_{i}')
                model.add(destination == prefix).only_enforce_if(selected[i])
                model.add(destination == 3+i-prefix).only_enforce_if(selected[i].Not())
                model.add_element(destination,after,head[i])
            model.add(sum(pieces) == target)
            heads[panel,t+1] = after; head = after; previous[cipher] = t
            location[cipher],blank_token = blank_token,destination_token
    proto = str(model.proto).encode()
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 719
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
    text = ''.join(logs); match = re.search(r'Starting search at ([0-9.]+)s',text)
    result = {'status':solver.status_name(status),'seconds':time.monotonic()-start,'native_seconds':solver.wall_time,
              'budget':budget,'workers':workers,'seed':719,'hints':0,'n':n,'full_cells':sum(map(len,panels.values())),
              'variables':len(model.proto.variables),'constraints':len(model.proto.constraints),
              'branches':solver.num_branches,'conflicts':solver.num_conflicts,
              'search_start_seconds':float(match[1]) if match else None,
              'model_sha256':hashlib.sha256(proto).hexdigest(),
              'log_sha256':hashlib.sha256((HERE/f'{name}.log').read_bytes()).hexdigest(),
              'last_occurrences':last_rows,'input_count':len(inputs),'windows':windows,
              'transport_edges':transport,'input_groups':len(selection),
              'input_group_points':{panel:[list(root((panel,t))) for t in range(len(row))] for panel,row in panels.items()}}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        board = [-1]*(total+1)
        for c,var in enumerate(addresses):
            board[masks.index(solver.value(var))] = c
        key = {'initial_board':board,'initial_head':list(range(n))}
        inverse_inputs = {sum(1<<i for i in p):j for j,p in enumerate(inputs)}
        result.update(key=key,key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                      inputs={panel:[inverse_inputs[solver.value(plain[panel,t])] for t in range(len(row))] for panel,row in panels.items()},
                      heads={panel:[[solver.value(v) for v in heads[panel,t+1]] for t in range(len(row))] for panel,row in panels.items()},
                      blanks={panel:[solver.value(blanks[panel,t]) for t in range(len(row))] for panel,row in panels.items()})
    (HERE/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,result['status'],result['seconds'],'search',result['search_start_seconds'],'branches',result['branches'],flush=True)
    return result
