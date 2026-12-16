import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def audit():
    result = HERE/"result.json"
    saved = read(result)
    for rel,digest in saved["hashes"].items():
        assert sha((ROOT/rel).read_bytes())==digest
    glyph_path = HERE.parent/"suffix_ring_glyph_orders/check.py"
    family = runpy.run_path(str(glyph_path))["inventory"]()
    assert sha(b"".join(map(bytes,family))) == saved["ring_inventory_sha256"]
    rows = read(ROOT/"data/corpus.json")["full"]
    sources = read(HERE/"sources.json")
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    checks = []
    for i, (case,dataset) in enumerate(zip(saved["results"],[s["rows"] for s in sources]+[rows],strict=True)):
        loc = [(p,t) for p,row in dataset.items() for t in range(3,len(row))]
        words = [dataset[p][t-2:t+1] for p,t in loc]
        ids = {cell:j for j,cell in enumerate(loc)}
        merged = [tuple(ids[tuple(cell)] for cell in e["cells"]) for e in ties]
        unit_rejected = 0
        min_forced,max_score = 83,0
        witness = case["accepted"][0] if case["accepted"] else None
        assert len(loc)==1009
        for ring in family:
            ranks = [ring.index(c) for c in range(83)]
            options = []
            forced = set()
            for x,y,z in words:
                a,b,c = ranks[x],ranks[y],ranks[z]
                normal = (c-a)%83
                half = normal*42%83
                if (a+half)%83==b:
                    options.append({normal,half})
                else:
                    options.append({normal})
                    forced.add(normal)
            min_forced = min(min_forced,len(forced))
            max_score = max(max_score,sum(bool(options[a]&options[b]) for a,b in merged))
            conflict = any(u and (2*u)%83 in forced for u in forced)
            unit_rejected += conflict
            if conflict:
                continue
            assert i<2 and witness and list(ring)==witness["ring"]==sources[i]["ring"]
            book = set(witness["codebook"])
            inverse = {}
            for j,(x,y,z) in enumerate(words):
                a,b,c = ranks[x],ranks[y],ranks[z]
                starts = {u for u in book if (c-u)%83==a or (
                    (c-u)%83==b and (b-u)%83==a)}
                actual = {u for u in book if (a+u)%83==c or (
                    (a+u)%83==b and (b+u)%83==c)}
                assert starts == actual == book&options[j]
                assert len(actual)==1
                inverse[j] = next(iter(actual))
            assert all(inverse[a]==inverse[b] for a,b in merged)
            assert sha(bytes(inverse.values()))==witness["inputs_sha256"]==sources[i]["inputs_sha256"]
        assert min_forced==case["min_codes_forced"] and unit_rejected==case["rejected_by_units"]
        assert len(family)-unit_rejected==len(case["accepted"])==len(case["with_ties"])
        assert max_score==case["max_pairwise_ties"]
        checks.append(dict(unit_rejected=unit_rejected,min_forced=min_forced,max_score=max_score))
    maximum_path = HERE/"maximum.json"
    maximum = read(maximum_path)
    for rel,digest in maximum["hashes"].items():
        assert sha((ROOT/rel).read_bytes())==digest
    assert pow(2,41,83)==82 and len({pow(2,i,83) for i in range(82)})==82
    pair = maximum["cases"][-1]["impossible"]
    assert len(pair)==1 and pair[0]["endpoints"]==[17,36]
    a,c = pair[0]["endpoints"]
    for key,x,z in [("forward",a,c),("reverse",c,a)]:
        observed = {}
        for p,row in rows.items():
            for t in range(3,len(row)):
                if row[t-2]==x and row[t]==z:
                    observed.setdefault(str(row[t-1]),[]).append([p,t])
        assert observed==pair[0][key] and len(observed)>=2
    evidence = dict(status="PASS", cases=checks, result_sha256=sha(result.read_bytes()),
                    maximum_sha256=sha(maximum_path.read_bytes()), forced_antipodal_pair=[a,c],
                    checker_sha256=sha(Path(__file__).read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(evidence,indent=2)+"\n",encoding="ascii")
    print(evidence)


if __name__=="__main__":
    audit()
