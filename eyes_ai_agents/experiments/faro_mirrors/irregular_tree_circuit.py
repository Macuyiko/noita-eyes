"""Compile all card-local continuous shared-prefix paths for an unknown head set."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from block_tree import prefix_tree, ROOT

n = 83
d = 7
source = ROOT/'data/corpus.json'


def build(rows):
    tree = prefix_tree(rows)
    clauses = []
    gates = {}
    initial = lambda c,x: n+1+n*c+x
    top = n+n*n
    for h in range(n):
        guard = [-1-h,-1-(h-1)%n]
        if h in (0,d):
            guard.append(-1-(d-h-1)%n)
        clauses.append(guard)
    for x in range(n):
        enc = CardEnc.atmost([initial(c,x) for c in range(n)],1,top_id=top)
        top = enc.nv
        clauses.extend(enc.clauses)

    def gate(is_or,a,b):
        # Literal zero here denotes true. Only positive gate use is needed.
        nonlocal top
        if a==b:
            return a
        if not a or not b:
            return 0 if is_or else a+b
        key = (is_or,min(a,b),max(a,b))
        if key not in gates:
            top += 1
            gates[key] = top
            clauses.extend([[-top,a,b]] if is_or else [[-top,a],[-top,b]])
        return gates[key]

    for c in range(n):
        states = [None]*len(tree)
        for v in reversed(range(len(tree))):
            acc = None
            for value,w in tree[v].items():
                after = states[w]
                if after is None and value!=c:
                    continue
                before = [0]*n if after is None else after[-1:]+after[:-1]
                alt = gate(True,before[0],before[d])
                before[0] = before[d] = alt
                if value==c:
                    before = [gate(False,x+1,l) for x,l in enumerate(before)]
                acc = before if acc is None else [gate(False,i,j) for i,j in zip(acc,before)]
            states[v] = acc
        clauses.append([initial(c,x) for x in range(n)])
        if states[0]:
            clauses.extend([-initial(c,x),lit] for x,lit in enumerate(states[0]) if lit)
    return clauses,initial


def replay(rows,heads,root):
    # Independent forward check via possible slots, intersecting child demands
    # in a separate integer bitmask implementation.
    tree = prefix_tree(rows)
    full = (1<<n)-1
    readable = sum(1<<h for h in heads)
    assert sorted(root)==list(range(n))
    for c,x in enumerate(root):
        back = [full]*len(tree)
        for v in reversed(range(len(tree))):
            for value,w in tree[v].items():
                m = back[w]
                m = ((m<<1)&full)|(m>>(n-1))
                if m&129:
                    m |= 129
                back[v] &= m & (readable if c==value else full)
        if not back[0]>>x&1:
            return False
    return True


def planted(rows,seed):
    rng = random.Random(seed)
    heads = sorted(rng.sample(range(1,82,2),33))
    special = {h for h in heads if rng.randrange(2) and
               ((d if h==0 else 0 if h==d else h)-1)%n not in heads}
    deck = rng.sample(range(n),n)
    tree = prefix_tree(rows)
    decks = [deck]+[None]*(len(tree)-1)
    outputs = {}
    for v,edges in enumerate(tree):
        for (c,w),h in zip(edges.items(),rng.sample(heads,len(edges))):
            state = decks[v].copy()
            outputs[v,c] = state[h]
            if h in special:
                state[0],state[d] = state[d],state[0]
            decks[w] = state[1:]+state[:1]
    plant = []
    for row in rows:
        v = 0
        ct = []
        for c in row:
            ct.append(outputs[v,c])
            v = tree[v][c]
        plant.append(ct)
    assert len(prefix_tree(plant))==len(tree)
    assert all(a!=b for row in plant for a,b in zip(row,row[1:]))
    return plant,heads,[deck.index(c) for c in range(n)],sorted(special)


def run(job):
    seed,count = job
    rows = [r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    info = {}
    if seed:
        rows,heads,root,special = planted(rows,seed)
        assert replay(rows,heads,root)
        info['key_hash'] = sha256(bytes(heads+[255]+root+[255]+special)).hexdigest()
    clauses,initial = build(rows[:count])
    info.update(input_hash=sha256(bytes(x for r in rows for x in r)).hexdigest(),clauses=len(clauses))
    if seed:
        with Cadical195(bootstrap_with=clauses) as pinned:
            assert pinned.solve(assumptions=[initial(c,x) for c,x in enumerate(root)]+
                                [i+1 if i in heads else -1-i for i in range(n)])
    with Cadical195(bootstrap_with=clauses) as sat:
        sat.conf_budget(80000)
        ok = sat.solve_limited()
        info.update(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats())
        if ok:
            model = set(sat.get_model())
            found = [i for i in range(n) if i+1 in model]
            order = [next(x for x in range(n) if initial(c,x) in model) for c in range(n)]
            assert replay(rows[:count],found,order)
            info.update(heads=found,root=order,all_nine=replay(rows,found,order))
    return f'{seed}/{count}',info


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = dict(pool.map(run,[(s,k) for s in (0,19311,19312,19313) for k in (8,9)]))
    files = [source,Path(__file__),Path(__file__).with_name('block_tree.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw1:end, eight-panel fits omit E5, all retrospective',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
    print([(k,v['status'],v.get('all_nine')) for k,v in results.items()])
