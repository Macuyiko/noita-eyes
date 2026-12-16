"""Physical three-card cycle beside an 80-slot wheel. Keep all compatible cycle labels."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from one_double_components import allowed,advance,source,prefix_tree
from irregular_card_heads import paths


def build(rows,d):
    n = 80
    clauses = []
    root = [[167+83*h+c for c in range(83)] for h in range(83)]
    top = root[-1][-1]
    def fresh():
        nonlocal top
        top += 1
        return top
    for col in zip(*root):
        clauses.append(list(col))
    for row in root:
        enc = CardEnc.atmost(row,1,top_id=top)
        top = enc.nv
        clauses.extend(enc.clauses)
    for h in range(n):
        if h not in (0,d):
            clauses.append([-1-h,-1-(h-1)%n])
        else:
            for b in (0,1):
                land = ((d-h if b else h)-1)%n
                clauses.append([-1-h,-1-land,-84-h if b else 84+h])
    clauses.extend(([81],[82],[-83]))
    for j,labels in enumerate(allowed(rows,3)):
        clauses.append([root[80+j][c] for c in labels])
    times = [set() for _ in range(83)]
    for row in rows:
        for t,c in enumerate(row):
            times[c].add(t)
    reach = paths(n,d,max(map(len,rows)))
    gate = {}
    for c,seen in enumerate(times):
        for x,masks in enumerate(reach):
            for mask in {masks[t] for t in seen}:
                if len(mask)==1:
                    lit = mask[0]
                else:
                    if mask not in gate:
                        gate[mask] = fresh()
                        clauses.append([-gate[mask],*mask])
                    lit = gate[mask]
                clauses.append([-root[x][c],lit])
    selections = {}
    @lru_cache(None)
    def has(token,c):
        if token<83:
            return root[token][c]
        bit,a,b = selections[token]
        v = fresh()
        for cond,u in ((bit,has(a,c)),(-bit,has(b,c))):
            clauses.extend(([cond,-v,u],[cond,v,-u]))
        return v
    tree = prefix_tree(rows)
    decks = {0:list(range(83))}
    for v,edges in enumerate(tree):
        deck = decks.pop(v)
        for c,w in edges.items():
            bit = fresh()
            for h,token in enumerate(deck):
                x = has(token,c)
                clauses.extend(([-x,1+h],[-x,-84-h,bit],[-x,84+h,-bit]))
            child = deck.copy()
            a,b = child[0],child[d]
            i = 83+len(selections)
            selections[i] = (bit,a,b)
            selections[i+1] = (bit,b,a)
            child[0],child[d] = i,i+1
            decks[w] = child[1:n]+child[:1]+child[-1:]+child[n:-1]
    has.cache_clear()
    return clauses,root


def run(job):
    d,start = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    rng = random.Random(194600+100*start+d)
    H = {d,d-1}
    for h in rng.sample(range(80),80):
        trial = H|{h}
        if all((x-1)%80 not in trial or (x in (0,d) and (d-x-1)%80 not in trial) for x in trial):
            H = trial
    K = {x for x in H if rng.choice([b for b in (0,1) if ((d-x if b and x in (0,d) else x)-1)%80 not in H])}
    H.update((80,81))
    K.add(80)
    deck = rng.sample(range(83),83)
    assert sum(advance(list(range(83)),80,d,h in K).index(h) in H for h in H)==1
    outcomes = {}
    states = {0:deck}
    last = {0:None}
    tree = prefix_tree(rows)
    for v,edges in enumerate(tree):
        state = states.pop(v)
        opts = [h for h in sorted(H) if state[h]!=last[v]]
        for (c,w),h in zip(edges.items(),rng.sample(opts,len(edges))):
            outcomes[v,c] = last[w] = state[h]
            states[w] = advance(state,80,d,h in K)
    plant = []
    for row in rows:
        v = 0
        sample = []
        for c in row:
            sample.append(outcomes[v,c])
            v = tree[v][c]
        plant.append(sample)
    cnf,root = build(plant,d)
    pins = [root[h][c] for h,c in enumerate(deck)]
    pins += [1+h if h in H else -1-h for h in range(83)]
    pins += [84+h if h in K else -84-h for h in H]
    with Cadical195(bootstrap_with=cnf) as sat:
        assert sat.solve(assumptions=pins)
    cnf,root = build(rows,d)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(12000)
        ok = sat.solve_limited()
        out = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats(),
                   plant_key=sha256(bytes(deck+[255]+sorted(H)+[255]+sorted(K))).hexdigest())
        if ok:
            model = set(sat.get_model())
            deck = [next(c for c,l in enumerate(r) if l in model) for r in root]
            heads = [h for h in range(83) if 1+h in model]
            special = [h for h in heads if 84+h in model]
            for row in rows:
                state = deck.copy()
                for c in row:
                    h = state.index(c)
                    assert h in heads
                    state = advance(state,80,d,h in special)
            out.update(deck=deck,heads=heads,special=special)
    return f'{d}/{start}',out


if __name__ == '__main__':
    result = Path(__file__).with_suffix('.json')
    here = Path(__file__).parent
    files = [source,Path(__file__),here/'one_double_components.py',here/'irregular_card_heads.py']
    out = dict(results={},coordinates='nine complete raw0/1 panels, previously examined',
               hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    with ProcessPoolExecutor(max_workers=12) as pool:
        jobs = [pool.submit(run,(d,s)) for d in range(1,40) for s in (0,1)]
        for future in as_completed(jobs):
            key,rec = future.result()
            out['results'][key] = rec
            tmp = result.with_suffix('.partial')
            tmp.write_text(json.dumps(out))
            tmp.replace(result)
    print({status:sum(r['status']==status for r in out['results'].values()) for status in ('SAT','UNSAT','UNKNOWN')})
