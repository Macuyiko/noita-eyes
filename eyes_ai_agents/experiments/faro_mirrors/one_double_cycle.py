"""Fit a common deterministic cycle with at most one double-producing edge."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import permutations,product
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195

source = Path(__file__).resolve().parents[2]/'data/corpus.json'


def cycle(rows,n,m,cap):
    # Orientation +1, rotate the one allowed read/read edge to 0 -> 1.
    full = (1<<m)-1
    visits = [set() for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):
            visits[c].add(t%m)
    options = [[] for _ in range(m)]
    demands = {}
    for x in range(m):
        for c,res in enumerate(visits):
            mask = sum(1<<((x+t)%m) for t in res)
            adjacent = mask & ((mask>>1)|((mask&1)<<(m-1)))
            if adjacent & (full ^ 1):
                continue
            options[x].append(c)
            demands[x,c] = mask
    if any(not opts for opts in options):
        return dict(status='empty')
    top = m
    ids = {}
    by_label = [[] for _ in range(n)]
    cnf = [[-1-x,-1-(x+1)%m] for x in range(1,m)]
    for x,opts in enumerate(options):
        col = []
        for c in opts:
            top += 1
            v = ids[x,c] = top
            col.append(v)
            by_label[c].append(v)
            mask = demands[x,c]
            while mask:
                bit = mask & -mask
                cnf.append([-v,bit.bit_length()])
                mask ^= bit
        cnf.append(col)
    for group in [*by_label,*[[ids[x,c] for c in opts] for x,opts in enumerate(options)]]:
        if len(group)>1:
            enc = CardEnc.atmost(group,1,top_id=top)
            top = max(top,enc.nv)
            cnf.extend(enc.clauses)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(cap)
        ok = sat.solve_limited()
        out = dict(status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[ok],conflicts=sat.accum_stats()['conflicts'])
        if ok:
            model = set(sat.get_model())
            labels = [next(c for c in opts if ids[x,c] in model) for x,opts in enumerate(options)]
            heads = [x for x in range(m) if x+1 in model]
            assert len(set(labels))==m
            assert sum((x+1)%m in heads for x in heads)<=1
            assert all((labels.index(c)+t)%m in heads for row in rows for t,c in enumerate(row) if c in labels)
            out.update(labels=labels,heads=heads)
        return out


def oracle(rows,n,m):
    for labels in permutations(range(n),m):
        needed = {(labels.index(c)+t)%m for r in rows for t,c in enumerate(r) if c in labels}
        if sum((x+1)%m in needed for x in needed)<=1:
            return True
    return False


def checks():
    rng = random.Random(1937)
    for m in range(1,7):
        for _ in range(12):
            rows = [[rng.randrange(6) for _ in range(9)] for _ in range(3)]
            assert (cycle(rows,6,m,100000)['status']=='SAT')==oracle(rows,6,m)
    for m in range(1,84):
        heads = {0,1%m}
        if m==2:
            heads = {0}
        labels = rng.sample(range(83),m)
        outside = sorted(set(range(83))-set(labels))
        rows = []
        for length in (99,103,118):
            row = []
            for t in range(length):
                choices = [labels[(h-t)%m] for h in heads]
                row.append(rng.choice(choices+outside))
            rows.append(row)
        # Hidden cycle is correct under the direct occurrence check.
        assert all((labels.index(c)+t)%m in heads for r in rows for t,c in enumerate(r) if c in labels)
        assert sum((x+1)%m in heads for x in heads)<=1


def scan(job):
    start,m = job
    rows = [r[start:] for r in json.loads(source.read_bytes())['full'].values()]
    return f'{start}/{m}',cycle(rows,83,m,50000)


if __name__ == '__main__':
    checks()
    with ProcessPoolExecutor(max_workers=8) as pool:
        results = dict(pool.map(scan,product((0,1),range(1,84))))
    for s in (0,1):
        print(s,{status:[m for m in range(1,84) if results[f'{s}/{m}']['status']==status]
                 for status in ('SAT','UNKNOWN')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end and raw1:end; previously examined',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
