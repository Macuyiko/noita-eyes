"""Check deterministic head classes on fitted roots; warm-start the nine-panel screen."""
from hashlib import sha256
import json
from pathlib import Path
from pysat.solvers import Cadical195
from irregular_tree_circuit import build,d,n,planted,replay,source


def physical(rows,heads,root,known=None):
    # Process in time order across panels. At first use branch over both legal
    # updates, keeping one permanent choice per head across all panels.
    deck = sorted(range(n),key=root.__getitem__)
    events = [(p,r[t]) for t in range(max(map(len,rows))) for p,r in enumerate(rows) if t<len(r)]
    states = [deck]*len(rows)
    bits = {} if known is None else {h:int(h in known) for h in heads}
    seen = 0
    deepest = 0
    def search(i,states):
        nonlocal seen,deepest
        seen += 1
        if seen>200000:
            raise TimeoutError
        while i<len(events):
            deepest = max(deepest,i)
            p,c = events[i]
            state = states[p]
            h = state.index(c)
            if h not in heads:
                return False
            if h not in bits:
                for bit in (0,1):
                    dest = (d-h if bit and h in (0,d) else h)-1
                    if dest%n not in heads:
                        bits[h] = bit
                        if search(i,states.copy()):
                            return True
                bits.pop(h,None)
                return False
            new = state.copy()
            if bits[h]:
                new[0],new[d] = new[d],new[0]
            states[p] = new[1:]+new[:1]
            i += 1
        return True
    try:
        ok = search(0,states)
    except TimeoutError:
        ok = None
    return dict(possible=ok,branches=seen,furthest_event=len(events) if ok else deepest)


if __name__ == '__main__':
    base = [r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    prior = Path(__file__).with_name('irregular_tree_circuit.json')
    fits = json.loads(prior.read_bytes())['results']
    outcomes = {}
    for k,fit in fits.items():
        seed,count = map(int,k.split('/'))
        if fit['status']!='SAT':
            continue
        rows = base
        if seed:
            rows,heads,root,special = planted(base,seed)
            if count==9:
                assert physical(rows,heads,root,known=special)['possible']
        outcomes[k] = physical(rows[:count],set(fit['heads']),fit['root'])
        print(k,outcomes[k],flush=True)
    old = fits['0/8']
    clauses,initial = build(base)
    with Cadical195(bootstrap_with=clauses) as sat:
        sat.set_phases([i+1 if i in old['heads'] else -i-1 for i in range(n)]+
                       [initial(c,x) for c,x in enumerate(old['root'])])
        sat.conf_budget(600000)
        ok = sat.solve_limited()
        warm = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats())
        if ok:
            model = set(sat.get_model())
            heads = [i for i in range(n) if i+1 in model]
            root = [next(x for x in range(n) if initial(c,x) in model) for c in range(n)]
            assert replay(base,heads,root)
            warm.update(heads=heads,root=root,physical=physical(base,set(heads),root))
    out = dict(rechecks=outcomes,nine_panel=warm,coordinates='raw1:end as N1931',
               hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (prior,source,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(outcomes,warm['status'],warm.get('physical'))
