"""Exhaust the two selected header switches for the remaining raw0 cases."""
from concurrent.futures import ProcessPoolExecutor,as_completed
import json
from hashlib import sha256
from pathlib import Path
from pysat.solvers import Cadical195
from wheel_header_coupling import extended
from wheel_token_cnf import build,source


def run(job):
    d,east1,east4 = job
    rows = list(json.loads(source.read_bytes())['full'].values())
    clauses,card = extended(rows,d)
    original,_ = build(rows,d)
    bits = [cl[2] for cl in original if len(cl)==3 and cl[0]<-166 and cl[1]==-84]
    del original
    starts = [bits[sum(map(len,rows[:j]))] for j in range(len(rows))]
    assert len(set(starts))==9
    # Identical first updates would give a single common initial deck at raw1.
    # Raw1 UNSAT at both these distances is independently recorded in the sweep.
    clauses.extend((starts,[-x for x in starts]))
    clauses.extend([[starts[0] if east1 else -starts[0]],[starts[6] if east4 else -starts[6]]])
    with Cadical195(bootstrap_with=clauses) as sat:
        sat.conf_budget(600000)
        ok = sat.solve_limited()
        out = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats())
        if ok:
            m = set(sat.get_model())
            root = [next(c for c in range(83) if card(h,c) in m) for h in range(83)]
            heads = [h for h in range(83) if h+1 in m]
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
    print(job,out['status'],out['stats']['conflicts'],flush=True)
    return '/'.join(map(str,job)),out


if __name__ == '__main__':
    result = Path(__file__).with_suffix('.json')
    here = Path(__file__).parent
    files = [source,Path(__file__),*[here/p for p in ('wheel_header_coupling.py','wheel_joined_scan.py',
             'wheel_shared_sweep.json','wheel_shared_scan.py','wheel_token_cnf.py','irregular_tree_circuit.py')]]
    out = dict(results={},hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files},
               coordinates='full nine raw0:end; cube on update after E1 and E4 raw0; preexposed')
    sweep = json.loads((here/'wheel_shared_sweep.json').read_bytes())['results']
    assert all(sweep[f'{d}/1']['status']=='UNSAT' for d in (4,6))
    with ProcessPoolExecutor(max_workers=8) as pool:
        jobs = [pool.submit(run,(d,a,b)) for d in (4,6) for a in range(2) for b in range(2)]
        for future in as_completed(jobs):
            key,record = future.result()
            out['results'][key] = record
            tmp = result.with_suffix('.partial')
            tmp.write_text(json.dumps(out))
            tmp.replace(result)
