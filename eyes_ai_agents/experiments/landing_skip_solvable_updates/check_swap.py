import hashlib
import itertools
import json
import random
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(f,x,b):
    current = f[x]
    while current==b:
        current = f[current]
    return current


def validate_books(archive):
    cycle = [pow(2,k,83) for k in range(82)]
    states = list(itertools.permutations(range(P),2))
    powers = [[(x+u)%P for x in range(P)] for u in range(P)]
    ordinary = [tuple(record(f,a,b) for a,b in states) for f in powers]
    best = 0
    for case in archive["cases"]:
        i = case["shift"]
        f = powers[i][:]
        f[:2] = f[:2][::-1]
        outputs = [record(f,a,b) for a,b in states]
        clash = {u for u,trace in enumerate(ordinary) if any(x==y for x,y in zip(trace,outputs,strict=True))}
        assert sorted(clash)==case["forbidden"]
        forbidden = next(j for j,v in enumerate(cycle) if v in clash)
        start = cycle[forbidden+1:]+cycle[:forbidden+1]
        paths = []
        length = 0
        for v in start:
            if v in clash:
                paths.append(length)
                length = 0
            else:
                length += 1
        assert length==0
        cap = 1+int(0 not in clash)+sum((n+1)//2 for n in paths)
        book = set(case["ordinary"])
        assert cap==case["capacity"]==len(book)+1
        assert not book&clash and not any(2*x%P in book for x in book if x)
        best = max(best,cap)
    assert best==archive["maximum"]==41
    assert [r["shift"] for r in archive["cases"] if r["capacity"]==best]==archive["shifts"]
    return len(archive["cases"])*P


def test_chart_archive(data,swap):
    source = HERE.parent/"suffix_ring_glyph_orders/check.py"
    charts = runpy.run_path(str(source))["inventory"]()
    assert hashlib.sha256(b"".join(map(bytes,charts))).hexdigest()==data["inventory_sha256"]
    target = read(ROOT/"data/corpus.json")["full"]
    cases = []
    codebook = swap["cases"][5]["ordinary"]
    for sample in data["sources"]:
        ring = sample["ring"]
        q = {v:i for i,v in enumerate(ring)}
        mapping = {u:[(a+u)%P for a in range(P)] for u in codebook+[83]}
        mapping[83] = [(a+5)%P for a in range(P)]
        mapping[83][:2] = mapping[83][:2][::-1]
        reverse = {u:[f.index(x) for x in range(P)] for u,f in mapping.items()}
        rng = random.Random(sample["seed"])
        for p,seq in sample["rows"].items():
            assert seq[:3]==target[p][:3] and len(seq)==len(target[p])
            for a,b,c in zip(seq[1:],seq[2:],seq[3:]):
                a,b,c = q[a],q[b],q[c]
                u = rng.choice(codebook+[83])
                assert record(mapping[u],a,b)==c and record(reverse[u],c,b)==a
    for i,(rows,case) in enumerate(zip([s["rows"] for s in data["sources"]]+[target],data["cases"],strict=True)):
        assert sum(map(len,rows.values()))==1036
        expected = []
        triples = [p for seq in rows.values() for p in zip(seq[1:],seq[2:],seq[3:])]
        for key in charts:
            rank = [key.index(x) for x in range(83)]
            forced = [set() for _ in range(P)]
            for a,b,c in triples:
                start,blank,end = rank[a],rank[b],rank[c]
                full = (end-start)%P
                if (start+42*full)%P!=blank:
                    forced[full].add(start)
            expected.append(sum(len(points)>4 for points in forced))
        assert expected==case["scores"] and min(expected)==case["minimum"]
        assert sum(x<=41 for x in expected)==case["passing"]
        if i<2:
            true = charts.index(tuple(data["sources"][i]["ring"]))
            assert expected[true]==case["known"] and case["passing"]==1
        cases.append(dict(minimum=min(expected),passed=case["passing"]))
    return cases


def main():
    paths = [HERE/"swap.json",HERE/"glyph.json"]
    swap,glyph = [read(p) for p in paths]
    for data in (swap,glyph):
        for rel,digest in data["hashes"].items():
            assert sha(ROOT/rel)==digest
    count = validate_books(swap)
    cases = test_chart_archive(glyph,swap)
    assert cases[-1]==dict(minimum=75,passed=0)
    receipt = dict(status="PASS",pair_checks=count,chart_cases=cases,
                   hashes={p.name:sha(p) for p in [*paths,Path(__file__).resolve()]})
    (HERE/"swap_audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="ascii")
    print(receipt)


if __name__=="__main__":
    main()
