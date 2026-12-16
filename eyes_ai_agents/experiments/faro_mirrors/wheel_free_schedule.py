"""Can an independently chosen physical switch per read satisfy all panels?"""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from pysat.solvers import Cadical195
from wheel_token_cnf import build, planted, source


def run(job):
    start,seed,layout = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    if seed:
        rows,heads,root,_ = planted(rows,seed)
    clauses,carries = build(rows,7)
    # The source puts tag variables in 84..166. Only the two read/update
    # implications have a token as first literal and a tag as second literal.
    # Remove them. The original slot-level guard still requires that each
    # readable slot has at least one safe update; events can choose either.
    def binds(cl):
        return len(cl)==3 and cl[0]<-166 and 84<=abs(cl[1])<=166
    loose = [cl for cl in clauses if not binds(cl)]
    assert len(clauses)-len(loose)==166*sum(map(len,rows))
    pins = []
    if seed:
        pins = [carries(x,c) for c,x in enumerate(root)]
        pins += [1+h if h in heads else -1-h for h in range(83)]
    if layout:
        fit = json.loads(layout_file.read_bytes())['nine_panel']
        pins += [1+h if h in fit['heads'] else -1-h for h in range(83)]
    with Cadical195(bootstrap_with=loose) as sat:
        sat.conf_budget(60000)
        ok = sat.solve_limited(assumptions=pins)
        out = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],
                   stats=sat.accum_stats(),clauses=len(loose))
        if seed:
            assert ok
        if ok:
            m = set(sat.get_model())
            found = [h for h in range(83) if 1+h in m]
            deck = [next(c for c in range(83) if carries(h,c) in m) for h in range(83)]
            assert sorted(deck)==list(range(83))
            bits = []
            # Recover the switch literal from the original pair of definitions.
            events = [cl[2] for cl in clauses if binds(cl) and cl[1]==-84]
            assert len(events)==sum(map(len,rows))
            t = 0
            for row in rows:
                state = deck.copy()
                word = []
                for c in row:
                    assert state.index(c) in found
                    swap = int(events[t] in m)
                    t += 1
                    if swap:
                        state[0],state[7] = state[7],state[0]
                    state = state[1:]+state[:1]
                    word.append(swap)
                bits.append(word)
            out.update(heads=found,deck=deck,words=bits)
    print(start,seed,out['status'],flush=True)
    return f'{start}/{seed}/{layout}',out


layout_file = Path(__file__).with_name('irregular_tree_physical.json')
if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(run,[(1,19311,False),(1,0,False),(0,0,False),(1,0,True)]))
    files = [source,Path(__file__),layout_file,Path(__file__).with_name('wheel_token_cnf.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='full nine raw1:end or raw0:end, all previously examined',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
