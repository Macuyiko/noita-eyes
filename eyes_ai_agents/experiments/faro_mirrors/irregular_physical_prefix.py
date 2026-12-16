"""Incrementally couple card paths to one deck update and one class per head."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from pysat.solvers import Cadical195
from irregular_tree_circuit import build,d,n,planted,replay,source

here = Path(__file__).parent
target_fit = here/'irregular_tree_physical.json'
plant_fits = here/'irregular_tree_circuit.json'


def decode(rows,heads,root,tags):
    deck = sorted(range(n),key=root.__getitem__)
    lengths = []
    for row in rows:
        state = deck.copy()
        count = 0
        for value in row:
            h = state.index(value)
            if h not in heads:
                break
            count += 1
            if h in tags:
                state[0],state[d] = state[d],state[0]
            state = state[1:]+state[:1]
        lengths.append(count)
    return lengths


def run(seed):
    rows = [r[1:] for r in json.loads(source.read_bytes())['full'].values()]
    if seed:
        rows,real_heads,real_root,real_tags = planted(rows,seed)
        warm = json.loads(plant_fits.read_bytes())['results'][f'{seed}/9']
    else:
        warm = json.loads(target_fit.read_bytes())['nine_panel']
    clauses,initial = build(rows)
    top = max(abs(x) for clause in clauses for x in clause)
    tags = list(range(top+1,top+n+1))
    top += n
    with Cadical195(bootstrap_with=clauses) as sat:
        def fresh():
            nonlocal top
            top += 1
            return top
        for h,tag in enumerate(tags):
            # Every readable slot has a safe landing under its assigned rule.
            for bit in (0,1):
                landing = ((d-h if bit and h in (0,d) else h)-1)%n
                sat.add_clause([-1-h,tag if bit==0 else -tag,-1-landing])
        parent = {}
        edges = {}
        move = {}
        @lru_cache(None)
        def position(c,node,h):
            if node==0:
                return initial(c,h)
            prev = (h+1)%n
            v = parent[node]
            a = position(c,v,prev)
            if prev not in (0,d):
                return a
            b = position(c,v,d-prev)
            y = fresh()
            bit = move[node]
            for gate,x in ((bit,a),(-bit,b)):
                sat.add_clause([gate,-x,y])
                sat.add_clause([gate,x,-y])
            return y
        def add_word(row):
            v = 0
            for c in row:
                if (v,c) not in edges:
                    w = len(edges)+1
                    edges[v,c] = w
                    parent[w] = v
                    bit = move[w] = fresh()
                    for h in range(n):
                        x = position(c,v,h)
                        sat.add_clause([-x,h+1])
                        sat.add_clause([-x,-bit,tags[h]])
                        sat.add_clause([-x,bit,-tags[h]])
                v = edges[v,c]
        sat.set_phases([i+1 if i in warm['heads'] else -i-1 for i in range(n)]+
                       [initial(c,x) for c,x in enumerate(warm['root'])])
        outcomes = []
        for width,panels in [(9,[4,5]),(9,range(9)),(24,range(9)),(max(map(len,rows)),range(9))]:
            for p in panels:
                add_word(rows[p][:width])
            sat.conf_budget(100000)
            ok = sat.solve_limited()
            rec = dict(width=width,panels=list(panels),status={None:'UNKNOWN',False:'UNSAT',True:'SAT'}[ok],
                       cumulative_conflicts=sat.accum_stats()['conflicts'])
            outcomes.append(rec)
            print(seed,width,len(panels),rec['status'],flush=True)
            if not ok:
                break
            model = set(sat.get_model())
            root = [next(x for x in range(n) if initial(c,x) in model) for c in range(n)]
            heads = [h for h in range(n) if h+1 in model]
            special = [h for h in heads if tags[h] in model]
            stops = decode(rows,heads,root,special)
            assert replay(rows,heads,root) and all(stops[p]>=min(width,len(rows[p])) for p in panels)
            rec.update(root=root,heads=heads,swap_heads=special,stops=stops,
                       key_sha256=sha256(bytes(root+[255]+heads+[255]+special)).hexdigest())
        if seed:
            assumptions = [initial(c,x) for c,x in enumerate(real_root)]
            assumptions += [h+1 if h in real_heads else -1-h for h in range(n)]
            assumptions += [tags[h] if h in real_tags else -tags[h] for h in real_heads]
            assert sat.solve(assumptions=assumptions)
            assert decode(rows,real_heads,real_root,real_tags)==list(map(len,rows))
    return seed,dict(outcomes=outcomes,input_sha256=sha256(bytes(c for row in rows for c in row)).hexdigest())


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run,[0,19311,19312,19313]))
    files = [source,Path(__file__),target_fit,plant_fits,here/'irregular_tree_circuit.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='raw1:end, zero based header inclusive; all nine previously examined',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
