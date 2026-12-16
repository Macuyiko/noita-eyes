import hashlib
import itertools
import json
import random
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
CHART = HERE.parent/"suffix_ring_glyph_orders/run.py"
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def emission(table,a,b):
    r = table[a]
    return table[b] if r==b else r


def check_four():
    count = 0
    for p in (3,5,7,11):
        for (x,y),u in itertools.product(itertools.combinations(range(p),2),range(p)):
            ordinary = [(a+u)%p for a in range(p)]
            special = ordinary[:]
            special[x],special[y] = special[y],special[x]
            scope = {x,y,(x-u)%p,(y-u)%p}
            for a,b in itertools.permutations(range(p),2):
                if emission(ordinary,a,b)!=emission(special,a,b):
                    assert a in scope
                count += 1
    return count


def planted(shape,ring,ordinary,seed):
    args = {u:[(a+u)%P for a in range(P)] for u in ordinary}
    special = [(a+5)%P for a in range(P)]
    special[0],special[1] = special[1],special[0]
    args[83] = special
    inverses = {tag:[f.index(i) for i in range(P)] for tag,f in args.items()}
    rank = {c:i for i,c in enumerate(ring)}
    rng = random.Random(seed)
    output = {}
    for panel,row in shape.items():
        rebuilt = row[:3]
        for _ in row[3:]:
            a,b = map(rank.__getitem__,rebuilt[-2:])
            tag = rng.choice(list(args))
            c = emission(args[tag],a,b)
            assert c!=b and emission(inverses[tag],c,b)==a
            assert [j for j,f in args.items() if emission(f,a,b)==c]==[tag]
            rebuilt.append(ring[c])
        output[panel] = rebuilt
    return dict(rows=output,ring=ring,seed=seed,codebook=sorted(args))


def requirement(rows,ring):
    rank = {c:i for i,c in enumerate(ring)}
    roots = [0]*P
    for trace in rows.values():
        for a,b,c in zip(trace[1:],trace[2:],trace[3:]):
            x,y,z = rank[a],rank[b],rank[c]
            if (z-y)%P!=(y-x)%P:
                roots[(z-x)%P] |= 1<<a
    return sum(bits.bit_count()>=5 for bits in roots)


def main():
    out = HERE/"glyph.json"
    assert not out.exists()
    charts = runpy.run_path(str(CHART))
    family = sorted(charts["finite_family"]())
    assert len(family)==2880
    corpus = read(CORPUS)["full"]
    book = read(HERE/"swap.json")["cases"][5]
    assert book["capacity"]==41 and len(book["ordinary"])==40
    samples = []
    for i,gray in enumerate((False,True)):
        ring = charts["construct"]((4,0,3,1,2),(2,0,1),(0,1,1),gray)
        samples.append(planted(corpus,ring,book["ordinary"],961100+i))
    results = []
    for i,data in enumerate([p["rows"] for p in samples]+[corpus]):
        assert sum(map(len,data.values()))==1036
        forced = [requirement(data,c) for c in family]
        minimum = min(forced)
        allowed = sum(x<=41 for x in forced)
        if i<2:
            actual = requirement(data,samples[i]["ring"])
            assert actual<=41
        else:
            actual = None
        results.append(dict(minimum=minimum,passing=allowed,known=actual,scores=forced))
        print(i,minimum,allowed,actual,flush=True)
    files = [CORPUS,CHART,HERE/"swap.json",HERE/"GLYPH_PLAN.md",Path(__file__).resolve()]
    data = dict(cases=results,sources=samples,inventory_sha256=hashlib.sha256(b"".join(map(bytes,family))).hexdigest(),
        small=check_four(),hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files})
    out.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
