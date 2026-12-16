"""Use one guard and one root for all card reachability clauses."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from irregular_card_heads import paths,source


def solve(rows,d):
    n = 83
    table = paths(n,d,max(map(len,rows)))
    times = [set() for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):
            times[c].add(t)
    clauses = []
    for h in range(n):
        guard = [-1-h,-1-(h-1)%n]
        if h in (0,d):
            guard.append(-1-(d-h-1)%n)
        clauses.append(guard)
    initial = lambda c,x: n+1+n*c+x
    top = n+n*n
    for x in range(n):
        enc = CardEnc.atmost([initial(c,x) for c in range(n)],1,top_id=top)
        top = enc.nv
        clauses.extend(enc.clauses)
    gates = {}
    for c,seen in enumerate(times):
        clauses.append([initial(c,x) for x in range(n)])
        for x,masks in enumerate(table):
            for m in {masks[t] for t in seen}:
                if len(m)==1:
                    lit = m[0]
                else:
                    if m not in gates:
                        top += 1
                        gates[m] = top
                        clauses.append([-top,*m])
                    lit = gates[m]
                clauses.append([-initial(c,x),lit])
    with Cadical195(bootstrap_with=clauses) as sat:
        sat.conf_budget(20000)
        answer = sat.solve_limited()
        out = dict(status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[answer],
                   conflicts=sat.accum_stats()['conflicts'])
        if answer:
            found = set(sat.get_model())
            root = [next(x for x in range(n) if initial(c,x) in found) for c in range(n)]
            heads = {h for h in range(n) if h+1 in found}
            assert sorted(root)==list(range(n))
            assert all((h-1)%n not in heads or (h in (0,d) and (d-h-1)%n not in heads) for h in heads)
            assert all(any(v-1 in heads for v in table[root[c]][t]) for c,seen in enumerate(times) for t in seen)
            out.update(root_by_label=root,heads=sorted(heads))
        return out


def scan(d):
    rows = list(json.loads(source.read_bytes())['full'].values())
    rng = random.Random(193000+d)
    deck = rng.sample(range(83),83)
    heads = rng.sample(range(1,82,2),33)
    special = {h for h in heads if rng.randrange(2) and
               ((d if h==0 else 0 if h==d else h)-1)%83 not in heads}
    plant = []
    for template in rows:
        state = deck.copy()
        row = []
        for _ in template:
            h = rng.choice(heads)
            row.append(state[h])
            if h in special:
                state[0],state[d] = state[d],state[0]
            state = state[1:]+state[:1]
        plant.append(row)
    positive = solve(plant,d)
    assert positive['status']!='UNSAT'
    return d,dict(plant=positive,key_hash=sha256(bytes(deck+heads+[255]+sorted(special))).hexdigest(),
                  frames=[solve([r[start:] for r in rows],d) for start in (0,1)])


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=5) as pool:
        results = dict(pool.map(scan,[1,2,7,21,41]))
    files = [source,Path(__file__),Path(__file__).with_name('irregular_card_heads.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='previously exposed, common root raw0/raw1 respectively',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
    for d,v in results.items():
        print(d,v['plant']['status'],[r['status'] for r in v['frames']])
