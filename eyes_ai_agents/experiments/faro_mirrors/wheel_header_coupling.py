"""Strengthen raw0 physical replay by linking body schedules after the two header updates."""
import json
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor,as_completed
import sys
from pysat.solvers import Cadical195
from wheel_joined_scan import joined
from wheel_shared_scan import plant,source
from wheel_token_cnf import build


def opening_clauses(rows,d,card,events):
    offset = 0
    schedules = []
    for row in rows:
        schedules.append(events[offset:offset+len(row)])
        offset += len(row)
    assert offset==len(events)
    clauses = []
    for a,b in combinations(range(len(rows)),2):
        x,y = schedules[a],schedules[b]
        seen = set()
        for i in range(1,min(len(x),len(y))):
            c = rows[a][i]
            if c != rows[b][i]:
                break
            seen.add(c)
            # Swapping before the header rotation exchanges the names of just
            # the two cards initially at 0,d. All other reads commute with
            # this relabeling while the bodies have identical ciphertext.
            affected = [card(h,v) for h in (0,d) for v in sorted(seen)]
            for eq in ([-x[i],y[i]],[x[i],-y[i]]):
                clauses.append([x[0],y[0],*eq])
                clauses.append([-x[0],-y[0],*eq])
                clauses.append([*affected,*eq])
    return clauses


def extended(rows,d):
    clauses,card = joined(rows,d)
    # Only the physical CNF prefix uses this ordered event clause. The
    # appended path circuit has remapped auxiliary variables.
    original,_ = build(rows,d)
    events = [cl[2] for cl in original if len(cl)==3 and cl[0]<-166 and cl[1]==-84]
    del original
    clauses.extend(opening_clauses(rows,d,card,events))
    return clauses,card


def run(d):
    rows = list(json.loads(source.read_bytes())['full'].values())
    positive,root,heads,special = plant(rows,d,0)
    cnf,card = extended(positive,d)
    pins = [card(h,c) for h,c in enumerate(root)]
    pins += [1+h if h in heads else -1-h for h in range(83)]
    pins += [84+h if h in special else -84-h for h in heads]
    with Cadical195(bootstrap_with=cnf) as sat:
        assert sat.solve(assumptions=pins)
    cnf,card = extended(rows,d)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(220000)
        ok = sat.solve_limited()
        result = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats(),
                      plant_sha256=sha256(bytes(root+[255]+heads+[255]+special)).hexdigest())
        if ok:
            m = set(sat.get_model())
            root = [next(c for c in range(83) if card(h,c) in m) for h in range(83)]
            heads = [h for h in range(83) if 1+h in m]
            special = [h for h in heads if 84+h in m]
            for row in rows:
                state = root.copy()
                for c in row:
                    h = state.index(c)
                    assert h in heads
                    if h in special:
                        state[0],state[d] = state[d],state[0]
                    state = state[1:]+state[:1]
            result.update(root=root,heads=heads,swap_heads=special)
    print(d,result['status'],result['stats']['conflicts'],flush=True)
    return str(d),result


if __name__ == '__main__':
    result = Path(__file__).with_suffix('.json')
    here = Path(__file__).parent
    files = [source,Path(__file__),*[here/p for p in ('wheel_joined_scan.py','wheel_shared_scan.py',
             'wheel_token_cnf.py','irregular_tree_circuit.py')]]
    hashes = {p.name:sha256(p.read_bytes()).hexdigest() for p in files}
    out = json.loads(result.read_bytes()) if result.exists() else dict(results={},hashes=hashes,
          coordinates='full nine raw0:end, all previously examined')
    assert hashes==out['hashes']
    with ProcessPoolExecutor(max_workers=10) as pool:
        for future in as_completed([pool.submit(run,int(d)) for d in sys.argv[1:] if d not in out['results']]):
            key,record = future.result()
            out['results'][key] = record
            tmp = result.with_suffix('.partial')
            tmp.write_text(json.dumps(out))
            tmp.replace(result)
