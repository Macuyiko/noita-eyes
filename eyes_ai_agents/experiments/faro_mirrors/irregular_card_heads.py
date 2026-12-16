"""Root domains from all observation times with card-local unknown guarded heads."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import random
from pathlib import Path
from pysat.solvers import Cadical195
from guarded_wheel import ROOT, match


def paths(n,d,horizon):
    result = []
    for x in range(n):
        reachable = {x}
        times = []
        for _ in range(horizon):
            times.append(tuple(1+i for i in sorted(reachable)))
            if reachable.intersection((0,d)):
                reachable.update((0,d))
            reachable = {(i-1)%n for i in reachable}
        result.append(times)
    return result


def domains(rows,n,d):
    times = [set() for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):
            times[c].add(t)
    table = paths(n,d,max(map(len,rows)))
    guards = []
    for h in range(n):
        clause = [-1-h,-1-(h-1)%n]
        if h in (0,d):
            clause.append(-1-((d-h)-1)%n)
        guards.append(clause)
    dom = [0]*n
    for c,seen in enumerate(times):
        for x,masks in enumerate(table):
            with Cadical195(bootstrap_with=guards+[masks[t] for t in seen]) as sat:
                if sat.solve():
                    dom[c] |= 1<<x
    return dom


def scan(d):
    n = 83
    rng = random.Random(192900+d)
    heads = {x for x in range(0,n-1,2) if rng.random()<0.85}
    special = {x for x in heads if rng.randrange(2) and
               ((d if x==0 else 0 if x==d else x)-1)%n not in heads}
    deck = rng.sample(range(n),n)
    plant = []
    full = json.loads(source.read_bytes())['full']
    for template in full.values():
        state = deck.copy()
        row = []
        for _ in template:
            h = rng.choice(sorted(heads))
            row.append(state[h])
            if h in special:
                state[0],state[d] = state[d],state[0]
            state = state[1:]+state[:1]
        plant.append(row)
    # Check every true assignment by evaluating its guard and reach clauses directly.
    table = paths(n,d,max(map(len,plant)))
    assert all((h-1)%n not in heads for h in heads)
    assert all(any(v-1 in heads for v in table[deck.index(c)][t])
               for row in plant for t,c in enumerate(row))
    if d in (1,21,41):
        dom = domains(plant,n,d)
        assert all(dom[c] & (1<<x) for x,c in enumerate(deck)) and match(dom,n)
    result = []
    for start in (0,1):
        dom = domains([row[start:] for row in full.values()],n,d)
        result.append(dict(domains=[hex(x) for x in dom],matched=match(dom,n),
                           empty_slots=n-(__import__('functools').reduce(int.__or__,dom)).bit_count()))
    return d,dict(frames=result,plant_hash=sha256(bytes(deck+sorted(heads)+[255]+sorted(special))).hexdigest())


source = ROOT/'data/corpus.json'
if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=8) as pool:
        results = dict(pool.map(scan,range(1,42)))
    out = dict(results=results,coords='raw0/raw1 common deck, previously examined panels',
               hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in
                       [source,Path(__file__),Path(__file__).with_name('guarded_wheel.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    for i in range(2):
        print(i,[d for d,v in results.items() if v['frames'][i]['matched']])
