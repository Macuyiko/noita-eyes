import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent/"suffix_ring_all_inside/result.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


DIGITS = [(i//25,(i//5)%5,i%5) for i in range(83)]


def canonical(ring):
    i = ring.index(0)
    rotated = tuple(ring[i:]+ring[:i])
    return min(rotated,(0,)+rotated[:0:-1])


def construct(order,axes,mirrors,gray):
    rank = [order.index(i) for i in range(5)]
    tables = [[(4-x if mirror else x) for x in rank] for mirror in mirrors]
    def position(value):
        a,b,c = [tables[i][DIGITS[value][axis]] for i,axis in enumerate(axes)]
        if gray:
            suffix = 5*b + (4-c if b%2 else c)
            return a*25 + (24-suffix if a%2 else suffix)
        return 25*a+5*b+c
    return canonical(sorted(range(83),key=position))


def finite_family():
    forms = {}
    for order,axes,mirrors,gray in itertools.product(itertools.permutations(range(5)),
        itertools.permutations(range(3)),itertools.product([0,1],repeat=3),[False,True]):
        ring = construct(order,axes,mirrors,gray)
        forms.setdefault(ring,dict(order=order,axes=axes,mirrors=mirrors,gray=gray))
    return forms


def planted(rows, ties, ring, seed):
    parent = {(n,t):(n,t) for n,row in rows.items() for t in range(3,len(row))}
    def root(cell):
        while parent[cell]!=cell:
            cell = parent[cell]
        return cell
    for e in ties:
        a,b = map(tuple,e["cells"])
        parent[root(b)] = root(a)
    rng = random.Random(seed)
    values = {cell:rng.randrange(82) for cell in sorted({root(c) for c in parent})}
    output = {}
    for name,row in rows.items():
        rebuilt = row[:3]
        for t in range(3,len(row)):
            a,b = rebuilt[-2:]
            reduced = [c for c in ring if c!=b]
            rebuilt.append(reduced[(reduced.index(a)+values[root((name,t))])%82])
        output[name] = rebuilt
    return output


def equations(rows, original):
    return [(eq["policy"],*(tuple(rows[n][t-2:t+1]) for n,t in eq["cells"])) for eq in original]


def evaluate(rows, forms, input_ties):
    begin = time.monotonic()
    ties = equations(rows,input_ties)
    joint = -1
    max_each = [0]*3
    retained = []
    best_h3 = -1
    h3_diagnostics = set()
    for ring in sorted(forms):
        q = [0]*83
        for i,c in enumerate(ring):
            q[c] = i
        def jump(word):
            a,b,c = word
            return (q[c]-q[a]-(q[c]>q[b])+(q[a]>q[b]))%82
        scores = [0]*3
        for group,a,b in ties:
            scores[group] += jump(a)==jump(b)
        for k in range(3):
            max_each[k] = max(max_each[k],scores[k])
        total = sum(scores)
        if total>joint:
            retained = []
            joint = total
        if total==joint:
            retained.append(dict(ring=ring,scores=scores))
        if scores[2]>best_h3:
            best_h3 = scores[2]
            h3_diagnostics.clear()
        if scores[2]==best_h3:
            h3_diagnostics.add(tuple(scores[:2]))
        assert time.monotonic()-begin < 60
    return dict(max_each=max_each,joint_max=joint,maximizers=retained,
        h3_maximizer_other_scores=sorted(h3_diagnostics),elapsed=time.monotonic()-begin,orders_evaluated=len(forms))


def main():
    out = HERE/"result.json"
    assert not out.exists()
    corpus_path = ROOT/"data/corpus.json"
    rows = read(corpus_path)["full"]
    ties = read(BASE)["retained"]
    assert sum(map(len,rows.values()))==1036 and len(ties)==93
    forms = finite_family()
    cases = []
    for gray in [False,True]:
        seed = 934000+gray
        ring = construct((4,0,3,1,2),(2,0,1),(0,1,1),gray)
        assert ring in forms
        source = planted(rows,ties,ring,seed)
        cases.append(dict(seed=seed,ring=ring,rows=source,ring_sha256=hashlib.sha256(bytes(ring)).hexdigest()))
    src = HERE/"sources.json"
    src.write_text(json.dumps(cases,indent=2))
    results = []
    for dataset in [s["rows"] for s in cases]+[rows]:
        assert sum(map(len,dataset.values()))==1036
        result = evaluate(dataset,forms,ties)
        results.append(result)
        print(result["orders_evaluated"],result["joint_max"],result["max_each"],len(result["maximizers"]),flush=True)
    assert all(tuple(c["ring"]) in [x["ring"] for x in result["maximizers"]] and result["joint_max"]==93
               for c,result in zip(cases,results[:2],strict=True))
    serial = b"".join(bytes(q) for q in sorted(forms))
    paths = [corpus_path,BASE,src,HERE/"run.py",HERE/"PLAN.md"]
    out.write_text(json.dumps(dict(descriptions=11520,distinct_orders=len(forms),orders_sha256=hashlib.sha256(serial).hexdigest(),
        results=results,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),indent=2))


if __name__=="__main__":
    main()
