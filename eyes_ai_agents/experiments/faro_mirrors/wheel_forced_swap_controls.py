"""Exercise the exceptional adjacent readable slots that require a swap."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.solvers import Cadical195
from wheel_shared_scan import encode,source
from block_tree import prefix_tree


def safe(h,H,d,bit):
    dest = (d-h if bit and h in (0,d) else h)-1
    return dest%83 not in H


def run(d):
    rng = random.Random(193600+d)
    H = {d,d-1}
    for h in rng.sample(range(83),83):
        trial = H|{h}
        if all(any(safe(x,trial,d,b) for b in (0,1)) for x in trial):
            H = trial
    special = {x for x in H if rng.choice([b for b in (0,1) if safe(x,H,d,b)])}
    assert d in special and not safe(d,H,d,0)
    root = rng.sample(range(83),83)
    rows = list(json.loads(source.read_bytes())['full'].values())
    tree = prefix_tree(rows)
    decks = {0:root}
    emitted = {}
    for v,edges in enumerate(tree):
        heads = rng.sample(sorted(H),len(edges))
        if v==0 and d not in heads:
            heads[0] = d
        for (c,w),h in zip(edges.items(),heads):
            state = decks[v].copy()
            emitted[v,c] = state[h]
            if h in special:
                state[0],state[d] = state[d],state[0]
            decks[w] = state[1:]+state[:1]
    plant = []
    for row in rows:
        v = 0
        ct = []
        for c in row:
            ct.append(emitted[v,c])
            v = tree[v][c]
        assert all(x!=y for x,y in zip(ct,ct[1:]))
        plant.append(ct)
    cnf,card = encode(plant,d)
    pins = [card(h,c) for h,c in enumerate(root)]+[1+h if h in H else -1-h for h in range(83)]
    tags = [84+h if h in special else -84-h for h in sorted(H) if h!=d]
    with Cadical195(bootstrap_with=cnf) as sat:
        assert sat.solve(assumptions=pins+tags+[84+d])
        assert not sat.solve(assumptions=pins+tags+[-84-d])
    return d,dict(positive=True,wrong_class_unsat=True,
        key=sha256(bytes(root+[255]+sorted(H)+[255]+sorted(special))).hexdigest(),
        input=sha256(bytes(x for row in plant for x in row)).hexdigest())


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=6) as pool:
        results = dict(pool.map(run,range(1,42)))
    files = [source,Path(__file__),Path(__file__).with_name('wheel_shared_scan.py'),
             Path(__file__).with_name('wheel_token_cnf.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
    print(len(results),'full-length positive and negative pairs passed')
