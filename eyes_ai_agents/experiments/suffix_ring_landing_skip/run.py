import hashlib
import itertools
import json
import random
import runpy
import time
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
TIES = HERE.parent/"suffix_ring_all_inside/result.json"
GLYPHS = HERE.parent/"suffix_ring_glyph_orders/run.py"
P = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def step(a,b,u,p):
    c = (a+u)%p
    return (c+u)%p if c==b else c


def candidates(a,b,c,p):
    if (a+c-2*b)%p==0:
        return frozenset(((c-a)%p,(b-a)%p))
    return frozenset(((c-a)%p,))


def preflight():
    count = 0
    for p in (3,5,7,11,13):
        for b,u in itertools.product(range(p),repeat=2):
            for a in range(p):
                if a==b:
                    continue
                c = step(a,b,u,p)
                assert c!=b and step(c,b,-u,p)==a
                count += 1
        for a,b,c in itertools.product(range(p),repeat=3):
            if a==b or c==b:
                continue
            actual = {u for u in range(p) if step(a,b,u,p)==c}
            assert candidates(a,b,c,p)==actual
            assert len(actual) in (1,2)
            if len(actual)==2:
                u,v = actual
                assert (2*u)%p==v or (2*v)%p==u
            count += 1
    assert len({pow(2,i,P) for i in range(P-1)})==P-1
    return count


def groups(rows,ties):
    cells = [(p,t) for p,row in rows.items() for t in range(3,len(row))]
    parent = dict(zip(cells,cells,strict=True))

    def root(x):
        while parent[x]!=x:
            x = parent[x]
        return x

    for tie in ties:
        a,b = map(tuple,tie["cells"])
        parent[root(b)] = root(a)
    return {x:root(x) for x in cells}


def plant(template,ties,ring,seed):
    rng = random.Random(seed)
    codes = [0]+[pow(2,j,P) for j in range(0,P-1,2)]
    assert len(set(codes))==42 and not set(codes[1:])&{2*u%P for u in codes[1:]}
    roots = groups(template,ties)
    inputs = {r:rng.choice(codes) for r in sorted(set(roots.values()))}
    q = {x:i for i,x in enumerate(ring)}
    rows = {}
    for name,row in template.items():
        made = row[:3]
        for t in range(3,len(row)):
            a,b = (q[x] for x in made[-2:])
            made.append(ring[step(a,b,inputs[roots[name,t]],P)])
        rows[name] = made
    plain = [inputs[r] for r in roots.values()]
    return dict(rows=rows,ring=ring,codes=codes,seed=seed,inputs_sha256=sha(bytes(plain)))


def codebook(options):
    options = set(options)
    if frozenset() in options:
        return None
    forced = {next(iter(s)) for s in options if len(s)==1}
    if any(2*u%P in forced for u in forced if u):
        return None
    clauses = [[-u-1,-(2*u%P)-1] for u in range(1,P)]
    clauses.extend([u+1 for u in sorted(s)] for s in sorted(tuple(sorted(s)) for s in options))
    with Solver(name="g4",bootstrap_with=clauses) as solver:
        if not solver.solve():
            return None
        signal = solver.get_model()
    book = {i-1 for i in signal if i>0}
    assert all(len(s&book)==1 for s in options)
    assert not any(2*u%P in book for u in book if u)
    return sorted(book)


def replay(rows,ring,code,ties):
    q = {x:i for i,x in enumerate(ring)}
    decoded = {}
    bumped = 0
    for name,row in rows.items():
        for t in range(3,len(row)):
            a,b,c = (q[x] for x in row[t-2:t+1])
            results = [u for u in code if step(a,b,u,P)==c]
            assert len(results)==1
            u = results[0]
            assert step(c,b,-u,P)==a
            bumped += (a+u)%P == b
            decoded[name,t] = u
    assert len(decoded)==1009
    assert all(decoded[tuple(e["cells"][0])]==decoded[tuple(e["cells"][1])] for e in ties)
    return dict(bumped=bumped,used=len(set(decoded.values())),
                inputs_sha256=sha(bytes(decoded.values())))


def evaluate(rows,ties,forms):
    start = time.monotonic()
    roots = groups(rows,ties)
    pairs = [tuple(tuple(e) for e in tie["cells"]) for tie in ties]
    words = {cell:rows[cell[0]][cell[1]-2:cell[1]+1] for cell in roots}
    accepted, tied = [],[]
    maximum, min_forced = 0,P
    rejected_by_units = 0
    for ring in sorted(forms):
        q = {x:i for i,x in enumerate(ring)}
        options = {cell:candidates(*(q[x] for x in word),P) for cell,word in words.items()}
        score = sum(bool(options[a]&options[b]) for a,b in pairs)
        maximum = max(score,maximum)
        forced = {next(iter(s)) for s in options.values() if len(s)==1}
        min_forced = min(min_forced,len(forced))
        unit_conflict = any((2*u)%P in forced for u in forced if u)
        rejected_by_units += unit_conflict
        book = None if unit_conflict else codebook(options.values())
        if book is not None:
            accepted.append(dict(ring=ring,codebook=book,**replay(rows,ring,book,[])))
            pooled = {}
            for cell,s in options.items():
                root = roots[cell]
                pooled[root] = pooled.get(root,s)&s
            with_ties = codebook(pooled.values())
            if with_ties is not None:
                tied.append(dict(ring=ring,codebook=with_ties,**replay(rows,ring,with_ties,ties)))
        assert time.monotonic()-start<120
    return dict(orders=len(forms),accepted=accepted,with_ties=tied,max_pairwise_ties=maximum,
                min_codes_forced=min_forced,rejected_by_units=rejected_by_units,seconds=time.monotonic()-start)


def main():
    outfile = HERE/"result.json"
    assert not outfile.exists()
    glyphs = runpy.run_path(str(GLYPHS))
    forms = glyphs["finite_family"]()
    assert len(forms)==2880
    rows = read(CORPUS)["full"]
    ties = read(TIES)["retained"]
    assert len(ties)==93 and sum(map(len,rows.values()))==1036
    sources = []
    for i,gray in enumerate((False,True)):
        ring = glyphs["construct"]((4,0,3,1,2),(2,0,1),(0,1,1),gray)
        assert ring in forms
        source = plant(rows,ties,ring,942000+i)
        assert replay(source["rows"],ring,source["codes"],ties)["inputs_sha256"]==source["inputs_sha256"]
        sources.append(source)
    source_path = HERE/"sources.json"
    source_path.write_text(json.dumps(sources,indent=2)+"\n",encoding="ascii")
    checks = preflight()
    results = []
    for i,dataset in enumerate([s["rows"] for s in sources]+[rows]):
        assert sum(map(len,dataset.values()))==1036
        result = evaluate(dataset,ties,forms)
        if i<2:
            assert sources[i]["ring"] in [a["ring"] for a in result["with_ties"]]
        results.append(result)
        print(i,result["min_codes_forced"],result["max_pairwise_ties"],len(result["accepted"]),
              len(result["with_ties"]),round(result["seconds"],3),flush=True)
    paths = [CORPUS,TIES,GLYPHS,source_path,Path(__file__).resolve(),HERE/"PLAN.md"]
    record = dict(checks=checks,results=results,ring_inventory_sha256=sha(b"".join(bytes(r) for r in sorted(forms))),
        hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in paths},
        key_hashes=[sha(bytes(s["ring"])) for s in sources])
    outfile.write_text(json.dumps(record,indent=2)+"\n",encoding="ascii")


if __name__ == "__main__":
    main()
