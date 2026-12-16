"""A guarded active wheel sharing one update with an unguarded cycle of size 1 or 3."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from block_tree import prefix_tree
from one_double_cycle import source


def allowed(rows,m):
    fixed = {0} if m==1 else {0,1}
    return [[c for c in range(83) if all((t+x)%m in fixed for row in rows
            for t,value in enumerate(row) if value==c)] for x in range(m)]


def advance(deck,n,d,swap):
    s = deck.copy()
    if swap:
        s[0],s[d] = s[d],s[0]
    return s[1:n]+s[:1]+s[-1:]+s[n:-1]


def solve(rows,m,d,pins=None):
    n = 83-m
    tree = prefix_tree(rows)
    top = 166
    clauses = []
    def var():
        nonlocal top
        top += 1
        return top
    root = [[var() for c in range(83)] for h in range(83)]
    for column in zip(*root):
        clauses.append(list(column))
    for row in root:
        enc = CardEnc.atmost(row,1,top_id=top)
        top = enc.nv
        clauses.extend(enc.clauses)
    for h in range(n):
        for b in (0,1):
            land = ((d-h if b and h in (0,d) else h)-1)%n
            clauses.append([-1-h,84+h if not b else -84-h,-1-land])
    for x,opts in enumerate(allowed(rows,m)):
        clauses.append([root[n+x][c] for c in opts])
        clauses.append([1+n+x if x in (0,1) else -1-n-x])
    parent = {}
    move = {}
    @lru_cache(None)
    def at(v,h,c):
        if not v:
            return root[h][c]
        p = parent[v]
        if h>=n:
            return at(p,n+(h-n-1)%m,c)
        orig = (h+1)%n
        a = at(p,orig,c)
        if orig not in (0,d):
            return a
        b = at(p,d-orig,c)
        y = var()
        for bit,x in ((move[v],a),(-move[v],b)):
            clauses.extend(([bit,-x,y],[bit,x,-y]))
        return y
    for v,edges in enumerate(tree):
        for c,w in edges.items():
            parent[w] = v
            bit = move[w] = var()
            for h in range(83):
                x = at(v,h,c)
                clauses.extend(([-x,1+h],[-x,84+h,-bit],[-x,-84-h,bit]))
    assumptions = []
    if pins:
        deck,H,K = pins
        assumptions = [root[h][c] for h,c in enumerate(deck)]
        assumptions += [1+h if h in H else -1-h for h in range(83)]
        assumptions += [84+h if h in K else -84-h for h in H]
    with Cadical195(bootstrap_with=clauses) as sat:
        sat.conf_budget(90000)
        ok = sat.solve_limited(assumptions=assumptions)
        out = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats())
        if ok:
            model = set(sat.get_model())
            deck = [next(c for c,x in enumerate(row) if x in model) for row in root]
            H = [h for h in range(83) if h+1 in model]
            K = [h for h in H if 84+h in model]
            for row in rows:
                state = deck.copy()
                for c in row:
                    h = state.index(c)
                    assert h in H
                    state = advance(state,n,d,h in K)
            assert sum(advance(list(range(83)),n,d,h in K).index(h) in H for h in H)==1
            out.update(deck=deck,heads=H,special=K)
    at.cache_clear()
    return out


def run(job):
    start,m = job
    n = 83-m
    d = n//2
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    rng = random.Random(193900+10*m+start)
    deck = rng.sample(range(83),83)
    H = sorted((set(range(1,n,2))-{d})|{n,n+(1%m)})
    K = {h for h in H if rng.randrange(2)}
    states = {0:deck}
    recent = {0:None}
    tree = prefix_tree(rows)
    outputs = {}
    for v,edges in enumerate(tree):
        state = states[v]
        choices = [h for h in H if state[h]!=recent[v]]
        for (c,w),h in zip(edges.items(),rng.sample(choices,len(edges))):
            outputs[v,c] = recent[w] = state[h]
            states[w] = advance(state,n,d,h in K)
    plant = []
    for row in rows:
        v = 0
        text = []
        for c in row:
            text.append(outputs[v,c])
            v = tree[v][c]
        plant.append(text)
    assert solve(plant,m,d,(deck,H,K))['status']=='SAT'
    out = solve(rows,m,d)
    out.update(plant_key_sha256=sha256(bytes(deck+[255]+H+[255]+sorted(K))).hexdigest(),
               plant_input_sha256=sha256(bytes(c for row in plant for c in row)).hexdigest())
    print(start,m,d,out['status'],flush=True)
    return f'{start}/{m}/{d}',out


if __name__ == '__main__':
    panels = json.loads(source.read_bytes())['full']
    options = {s:allowed([r[s:] for r in panels.values()],3) for s in (0,1)}
    ties = {}
    for a in product(*options[0]):
        assert len(set(a))==3
        def category(t):
            c = panels['W1'][t]
            return (a.index(c)+t)%3 if c in a else None
        ties[str(a)] = [j for j in range(23) if category(34+j)!=category(64+j)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = dict(pool.map(run,product((0,1),(1,3))))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        cycle_options=options,w1_forced_differences=ties,coordinates='raw0/1 full panels; previously exposed',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
