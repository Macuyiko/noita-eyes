"""Independent direct physical wheel encoding using a deck of symbolic card tokens."""
import json
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Glucose42
from irregular_tree_circuit import source,planted


def build(rows,d):
    n = 83
    clauses = []
    top = 2*n
    def var():
        nonlocal top
        top += 1
        return top
    # Token ids below 83 are actual initial slots. Later tokens select one
    # of two earlier tokens according to an event's swap bit.
    selectors = {}
    literals = {}
    def carries(token,c):
        key = (token,c)
        if key not in literals:
            lit = literals[key] = var()
            if token in selectors:
                switch,ordinary,swapped = selectors[token]
                for cond,src in ((switch,ordinary),(-switch,swapped)):
                    x = carries(src,c)
                    clauses.extend(([cond,-x,lit],[cond,x,-lit]))
        return literals[key]
    for c in range(n):
        clauses.append([carries(h,c) for h in range(n)])
    for h in range(n):
        # A slot has one card. Running prefix indicators forbid duplicate labels.
        used = 0
        for c in range(n):
            x = carries(h,c)
            if used:
                clauses.append([-used,-x])
            if c<n-1:
                nxt = var()
                clauses.append([-x,nxt])
                if used:
                    clauses.append([-used,nxt])
                used = nxt
        tag = n+1+h
        for swap in (False,True):
            land = ((d-h if swap and h in (0,d) else h)-1)%n
            clauses.append([-1-h, -tag if swap else tag,-1-land])
    # Separate symbolic executions for each panel; identical openings must
    # still behave identically as the initial deck and head tags are shared.
    for row in rows:
        deck = list(range(n))
        for c in row:
            bit = var()
            for h,token in enumerate(deck):
                x = carries(token,c)
                tag = n+1+h
                clauses.extend(([-x,h+1],[-x,-tag,bit],[-x,tag,-bit]))
            a,b = deck[0],deck[d]
            i = n+len(selectors)
            selectors[i] = (bit,a,b)
            selectors[i+1] = (bit,b,a)
            deck[0],deck[d] = i,i+1
            deck = deck[1:]+deck[:1]
    return clauses,carries


def run(job):
    start,seed = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    pins = []
    if seed:
        rows,heads,root,tags = planted(rows,seed)
    clauses,carries = build(rows,7)
    if seed:
        pins = [carries(x,c) for c,x in enumerate(root)]
        pins += [1+h if h in heads else -1-h for h in range(83)]
        pins += [84+h if h in tags else -84-h for h in heads]
    with Glucose42(bootstrap_with=clauses) as sat:
        sat.conf_budget(180000)
        answer = sat.solve_limited(assumptions=pins)
        out = dict(status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[answer],
                   stats=sat.accum_stats(),clauses=len(clauses))
        if seed:
            assert answer
    print(start,seed,out['status'],flush=True)
    return f'{start}/{seed}',out


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(run,[(1,19311),(1,0),(0,0)]))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw1:end or raw0:end; preexposed; distance seven',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
