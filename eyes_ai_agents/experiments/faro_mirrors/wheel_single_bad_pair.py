"""Physical 83-cycle plus one optional swap, with at most one unsafe read bigram."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from wheel_shared_scan import encode,source
from block_tree import prefix_tree


def build(rows,d):
    cnf,card = encode(rows,d)
    top = max(abs(x) for cl in cnf for x in cl)
    bad = [top+1+h for h in range(83)]
    replaced = 0
    for cl in cnf:
        if len(cl)==3 and -83<=cl[0]<=-1 and 84<=abs(cl[1])<=166 and -83<=cl[2]<=-1:
            cl.append(bad[-cl[0]-1])
            replaced += 1
    assert replaced==166
    cnf.extend(CardEnc.atmost(bad,1,top_id=bad[-1]).clauses)
    return cnf,card,bad


def control(rows,d,start):
    rng = random.Random(193800+100*start+d)
    H = {9,10}
    for h in rng.sample(range(83),83):
        if h not in (0,d) and (h-1)%83 not in H and (h+1)%83 not in H:
            H.add(h)
    special = {h for h in H if rng.randrange(2)}
    assert [(h,(h-1)%83) for h in H if (h-1)%83 in H]==[(10,9)]
    root = rng.sample(range(83),83)
    tree = prefix_tree(rows)
    decks = {0:root}
    last = {0:None}
    outputs = {}
    for v,edges in enumerate(tree):
        options = [h for h in sorted(H) if (last[v],h)!=(10,9)]
        for (c,w),h in zip(edges.items(),rng.sample(options,len(edges))):
            state = decks[v].copy()
            outputs[v,c] = state[h]
            if h in special:
                state[0],state[d] = state[d],state[0]
            decks[w] = state[1:]+state[:1]
            last[w] = h
    samples = []
    for row in rows:
        v = 0
        out = []
        for c in row:
            out.append(outputs[v,c])
            v = tree[v][c]
        assert all(x!=y for x,y in zip(out,out[1:]))
        samples.append(out)
    cnf,card,bad = build(samples,d)
    pins = [card(h,c) for h,c in enumerate(root)]
    pins += [1+h if h in H else -1-h for h in range(83)]
    pins += [84+h if h in special else -84-h for h in H]
    with Cadical195(bootstrap_with=cnf) as sat:
        assert sat.solve(assumptions=pins)
        assert not sat.solve(assumptions=pins+[-x for x in bad])
    return dict(key=sha256(bytes(root+[255]+sorted(H)+[255]+sorted(special))).hexdigest(),
                input=sha256(bytes(c for row in samples for c in row)).hexdigest())


def run(job):
    d,start = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    out = dict(control=control(rows,d,start))
    cnf,card,_ = build(rows,d)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(65000)
        ok = sat.solve_limited()
        out.update(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats())
        if ok:
            m = set(sat.get_model())
            root = [next(c for c in range(83) if card(h,c) in m) for h in range(83)]
            H = [h for h in range(83) if h+1 in m]
            special = [h for h in H if 84+h in m]
            lands = {h:((d-h if h in special and h in (0,d) else h)-1)%83 for h in H}
            unsafe = [(h,t) for h,t in lands.items() if t in H]
            assert len(unsafe)<=1
            for row in rows:
                state = root.copy()
                for c in row:
                    h = state.index(c)
                    assert h in H
                    if h in special:
                        state[0],state[d] = state[d],state[0]
                    state = state[1:]+state[:1]
            out.update(root=root,heads=H,special=special,unsafe=unsafe)
    print(d,start,out['status'],flush=True)
    return f'{d}/{start}',out


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=8) as pool:
        results = dict(pool.map(run,[(d,s) for d in (1,2,7,21,41) for s in (0,1)]))
    files = [source,Path(__file__),Path(__file__).with_name('wheel_shared_scan.py'),
             Path(__file__).with_name('wheel_token_cnf.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end or raw1:end; preexposed',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
