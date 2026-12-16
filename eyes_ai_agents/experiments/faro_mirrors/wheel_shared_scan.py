"""Replay the exact wheel with shared prefix switches and precomputed root domains."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.solvers import Cadical195
from wheel_token_cnf import build,source
from block_tree import prefix_tree

domain_file = Path(__file__).with_name('irregular_card_heads.json')


def plant(template,d,start):
    rng = random.Random(193500+100*start+d)
    heads = sorted(rng.sample(range(1,82,2),33))
    special = [h for h in heads if rng.randrange(2) and
               ((d-h if h in (0,d) else h)-1)%83 not in heads]
    root = rng.sample(range(83),83)
    tree = prefix_tree(template)
    decks = {0:root}
    out = {}
    for v,edges in enumerate(tree):
        state = decks[v]
        for (c,w),h in zip(edges.items(),rng.sample(heads,len(edges))):
            out[v,c] = state[h]
            s = state.copy()
            if h in special:
                s[0],s[d] = s[d],s[0]
            decks[w] = s[1:]+s[:1]
    rows = []
    for row in template:
        v = 0
        emitted = []
        for c in row:
            emitted.append(out[v,c])
            v = tree[v][c]
        rows.append(emitted)
    return rows,root,heads,special


def encode(rows,d):
    cnf,carries = build(rows,d)
    events = [cl[2] for cl in cnf if len(cl)==3 and cl[0]<-166 and cl[1]==-84]
    assert len(events)==sum(map(len,rows))
    tree = prefix_tree(rows)
    switches = {}
    it = iter(events)
    for row in rows:
        v = 0
        for c in row:
            v = tree[v][c]
            bit = next(it)
            if v in switches:
                old = switches[v]
                cnf.extend(([-bit,old],[bit,-old]))
            else:
                switches[v] = bit
    return cnf,carries


def run(job):
    d,start = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    positive,root,heads,special = plant(rows,d,start)
    cnf,carries = encode(positive,d)
    pins = [carries(h,c) for h,c in enumerate(root)]
    pins += [1+h if h in heads else -1-h for h in range(83)]
    pins += [84+h if h in special else -84-h for h in heads]
    with Cadical195(bootstrap_with=cnf) as s:
        assert s.solve(assumptions=pins)
    cnf,carries = encode(rows,d)
    dom = json.loads(domain_file.read_bytes())['results'][str(d)]['frames'][start]['domains']
    for c,mask in enumerate(dom):
        allowed = int(mask,16)
        cnf.extend([-carries(h,c)] for h in range(83) if not allowed>>h&1)
    out = dict(plant_key=sha256(bytes(root+[255]+heads+[255]+special)).hexdigest())
    with Cadical195(bootstrap_with=cnf) as s:
        s.conf_budget(80000)
        ok = s.solve_limited()
        out.update(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=s.accum_stats())
        if ok:
            model = set(s.get_model())
            root = [next(c for c in range(83) if carries(h,c) in model) for h in range(83)]
            heads = [h for h in range(83) if 1+h in model]
            special = [h for h in heads if 84+h in model]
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
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = dict(pool.map(run,[(d,s) for d in (2,1,21,41) for s in (0,1)]))
    files = [source,Path(__file__),Path(__file__).with_name('wheel_token_cnf.py'),domain_file]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end or raw1:end; previously examined',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
