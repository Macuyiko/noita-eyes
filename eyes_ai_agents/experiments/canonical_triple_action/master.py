import hashlib
import itertools
import json
from pathlib import Path
import re
import time
import cycle
import gauge
from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent


def fit(maps,n,name,budget,blocked=(),fixed=None,workers=16):
    started = time.monotonic(); triples = list(itertools.combinations(range(n),3))
    domain = [sum(1<<c for c in p) for p in triples]; total = len(domain)
    model = cp_model.CpModel(); masks = [domain[0]]; bits = [[int(c<3) for c in range(n)]]
    for token in range(1,total):
        row = [model.new_bool_var(f'b{token}_{c}') for c in range(n)]
        mask = model.new_int_var_from_domain(cp_model.Domain.from_values(domain[1:]),f'q{token}')
        model.add(sum(row)==3); model.add(mask==sum((1<<c)*row[c] for c in range(n)))
        bits.append(row); masks.append(mask)
    model.add_all_different(masks[1:])
    for c in range(n):
        model.add(sum(row[c] for row in bits)==(n-1)*(n-2)//2)
    for a,b in itertools.combinations(range(n),2):
        indicators = [int(a<3 and b<3)]
        for token in range(1,total):
            both = model.new_bool_var(f'both{token}_{a}_{b}')
            model.add(both<=bits[token][a]); model.add(both<=bits[token][b])
            model.add(both>=bits[token][a]+bits[token][b]-1); indicators.append(both)
        model.add(sum(indicators)==n-2)
    # Canonicalize the LAST action instead of sorting chart columns.
    # Those two gauge choices must not be imposed together.
    actions = []
    cycle_records = cycle.evaluate(maps,[(p,cycle.inventory(p)) for p in cycle.partitions(n)])['records']
    for j,mapping in enumerate(maps):
        action = [model.new_int_var(0,n-1,f'action{j}_{c}') for c in range(n)]
        model.add_all_different(action)
        for x,y in mapping.items():
            for c in range(n):
                model.add_element(action[c],bits[y],bits[x][c])
        actions.append(action)
        # Fixed-card counts of all powers uniquely determine the cycle inventory.
        count_vars=[]
        powers=action
        for d in range(1,n+1):
            if d>1:
                next_power=[model.new_int_var(0,n-1,f'pow{j}_{d}_{c}') for c in range(n)]
                for c in range(n): model.add_element(powers[c],action,next_power[c])
                powers=next_power
            fixed_flags=[]
            for c in range(n):
                same=model.new_bool_var(f'fixed{j}_{d}_{c}')
                model.add(powers[c]==c).only_enforce_if(same)
                model.add(powers[c]!=c).only_enforce_if(~same)
                fixed_flags.append(same)
            count=model.new_int_var(0,n,f'count{j}_{d}')
            model.add(count==sum(fixed_flags)); count_vars.append(count)
        allowed=cycle_records[j]['allowed']
        table=[[sum(size for size in part if d%size==0) for d in range(1,n+1)] for part in allowed]
        model.add_allowed_assignments(count_vars,table)
    allowed_last={tuple(part) for part in cycle_records[-1]['allowed']}
    canonical_actions=[p for p in gauge.representatives(n) if cycle.cycle_type(p) in allowed_last]
    model.add_allowed_assignments(actions[-1],canonical_actions)
    for values in blocked:
        model.add_forbidden_assignments(masks[1:],[values[1:]])
    if fixed is not None:
        assert fixed[0]==domain[0]
        for token,value in enumerate(fixed[1:],1):
            model.add(masks[token]==value)
    proto = str(model.proto).encode(); solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 726
    solver.parameters.max_time_in_seconds = max(.001,budget-(time.monotonic()-started))
    solver.parameters.log_search_progress = True; solver.parameters.log_to_stdout = False
    logs = []
    with (HERE/f'{name}.log').open('w') as live:
        def log(message):
            logs.append(message); live.write(message); live.flush()
            if 'Starting search at' in message:
                print(name,message.strip(),flush=True)
        solver.log_callback = log; status = solver.solve(model)
    text = ''.join(logs); start_search = re.search(r'Starting search at ([0-9.]+)s',text)
    result = {'status':solver.status_name(status),'seconds':time.monotonic()-started,
              'native_seconds':solver.wall_time,'budget':budget,'workers':workers,'seed':726,'hints':0,
              'canonical_actions':canonical_actions,
              'allowed_card_cycle_types':[r['allowed'] for r in cycle_records],
              'blocked_charts':len(blocked),'variables':len(model.proto.variables),'constraints':len(model.proto.constraints),
              'branches':solver.num_branches,'conflicts':solver.num_conflicts,
              'search_start_seconds':float(start_search[1]) if start_search else None,
              'model_sha256':hashlib.sha256(proto).hexdigest(),
              'log_sha256':hashlib.sha256((HERE/f'{name}.log').read_bytes()).hexdigest()}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result['masks'] = [solver.value(v) if not isinstance(v,int) else v for v in masks]
        result['actions'] = [[solver.value(v) for v in action] for action in actions]
    (HERE/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,result['status'],result['seconds'],'search',result['search_start_seconds'],'branches',result['branches'],flush=True)
    return result
