"""Recheck capped distances with both independent-card paths and physical updates."""
from concurrent.futures import ProcessPoolExecutor,as_completed
import json
from hashlib import sha256
from pathlib import Path
import sys
from pysat.solvers import Cadical195
import irregular_tree_circuit as paths
from wheel_shared_scan import encode,plant,source


def joined(rows,d):
    physical,carries = encode(rows,d)
    top = max(abs(x) for cl in physical for x in cl)
    paths.d = d
    loose,initial = paths.build(rows)
    rename = {h+1:h+1 for h in range(83)}
    for c in range(83):
        for h in range(83):
            rename[initial(c,h)] = carries(h,c)
    # Keep path-circuit auxiliary variables disjoint from all physical variables.
    for cl in loose:
        physical.append([(1 if x>0 else -1)*rename.get(abs(x),top+abs(x)) for x in cl])
    for h in range(83):
        if h not in (0,d):
            physical.append([-1-h,-1-(h-1)%83])
    return physical,carries


def solve(job):
    d,start = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    positive,root,heads,special = plant(rows,d,start)
    cnf,card = joined(positive,d)
    pins = [card(h,c) for h,c in enumerate(root)]
    pins += [1+h if h in heads else -1-h for h in range(83)]
    pins += [84+h if h in special else -84-h for h in heads]
    with Cadical195(bootstrap_with=cnf) as sat:
        assert sat.solve(assumptions=pins)
    cnf,card = joined(rows,d)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(180000)
        ok = sat.solve_limited()
        out = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats(),
                   plant_key=sha256(bytes(root+[255]+heads+[255]+special)).hexdigest())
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
            out.update(root=root,heads=heads,swap_heads=special)
    print(d,start,out['status'],out['stats']['conflicts'],flush=True)
    return f'{d}/{start}',out


if __name__ == '__main__':
    result = Path(__file__).with_suffix('.json')
    files = [source,Path(__file__),Path(paths.__file__),Path(__file__).with_name('wheel_shared_scan.py'),
             Path(__file__).with_name('wheel_token_cnf.py')]
    hashes = {p.name:sha256(p.read_bytes()).hexdigest() for p in files}
    out = json.loads(result.read_bytes()) if result.exists() else dict(results={},hashes=hashes,
          coordinates='raw0:end or raw1:end, all nine panels, previously examined')
    assert hashes==out['hashes']
    jobs = [tuple(map(int,arg.split('/'))) for arg in sys.argv[1:] if arg not in out['results']]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for future in as_completed([pool.submit(solve,j) for j in jobs]):
            key,record = future.result()
            out['results'][key] = record
            tmp = result.with_suffix('.partial')
            tmp.write_text(json.dumps(out))
            tmp.replace(result)
