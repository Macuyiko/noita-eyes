import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N927 = HERE.parent/"suffix_ring_jump"
N929 = HERE.parent/"suffix_ring_short_sums"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def physical(rows, ring):
    assert sorted(ring)==list(range(83))
    positions = {c:p for p,c in enumerate(ring)}
    decoded = {}
    for name,row in rows.items():
        for t in range(3,len(row)):
            oldest,omitted,new = row[t-2:t+1]
            a,b = positions[oldest],positions[new]
            p = a
            u = 0
            while p!=b:
                p = (p+1)%83
                if ring[p]!=omitted:
                    u+=1
            p = b
            for _ in range(u):
                p = (p-1)%83
                if ring[p]==omitted:
                    p = (p-1)%83
            assert p==a and u<82
            decoded[name,t] = u
    assert len(decoded)==1009
    return decoded,positions


def verify_ring(rows,ring,eqs,bounds,orient):
    codes,rank = physical(rows,ring)
    assert all(codes[tuple(e["cells"][0])]==codes[tuple(e["cells"][1])] for e in eqs)
    for b in bounds:
        a,c = b["labels"]
        assert (rank[a]-rank[c])%83 in b["residues"]
    if orient:
        assert rank[26]==0 and rank[79]<rank[5] and rank[57]==rank[5]+1 and rank[57]<rank[63]
    return len(set(codes.values()))


def main():
    result = read(HERE/"result.json")
    for name,h in result["hashes"].items():
        assert sha(ROOT/name)==h
    sources = read(N927/"sources.json")
    basis = read(N929/"result.json")["results"]
    supplements = read(N929/"chain.json")["outcomes"]
    actual = read(ROOT/"data/corpus.json")["full"]
    rows = [s["rows"] for s in sources]+[actual]
    for i,witness in enumerate(result["known"]):
        ring = witness["rank"]
        key = sources[i]["ring"]
        assert result["source_key_hashes"][i]==hashlib.sha256(bytes(key)).hexdigest()
        offset = key.index(0)
        assert ring==key[offset:]+key[:offset]
        assert witness["status"] in ["OPTIMAL","FEASIBLE"] and ring[0]==0
        verify_ring(rows[i],ring,basis[i]["equations"],supplements[i][-1]["restricted"],False)
    audit = []
    for i,(data,case,saved,bounds) in enumerate(zip(rows,result["outcomes"],basis,supplements,strict=True)):
        eqs = saved["equations"]
        assert len(eqs)==96 and sum(map(len,data.values()))==1036
        assert all(data[p][t-2:t+1]==tri for eq in eqs for (p,t),tri in
                   zip(eq["cells"],[eq["left"],eq["right"]],strict=True))
        domains = {tuple(d["labels"]):{(v+41)%83-41 for v in d["residues"]} for d in bounds[-1]["restricted"]}
        def difference(a,b):
            if a==b:
                return {0}
            key = tuple(sorted([a,b]))
            vals = domains.get(key,set(range(-41,42))-{0})
            return vals if a<b else {-x for x in vals}
        plain = 0
        for eq in eqs:
            a,_,c = eq["left"]
            b,_,d = eq["right"]
            ends, starts = difference(c,d), difference(a,b)
            if max(ends)-min(starts) <=81 and min(ends)-max(starts)>=-81:
                plain += 1
        assert plain==case["direct_integer_ties"] and len(domains)==case["bounded_differences"]
        log_path = HERE/(case["label"]+".log")
        assert sha(log_path)==case["log_sha256"]
        log = log_path.read_text(encoding="utf8")
        assert "num_search_workers: 16" in log
        assert re.search(r"status:\s+"+case["status"]+r"\b",log)
        starts = re.search(r"Starting search at\s+([0-9.]+)s",log)
        if "ring" in case:
            support = verify_ring(data,case["ring"],eqs,bounds[-1]["restricted"],i==2)
            assert support==case["input_support"]
        audit.append(dict(label=case["label"],status=case["status"],search_start=float(starts[1]) if starts else None,
                          plain_equalities=plain,bounds=len(domains)))
    out = dict(status="PASS",cases=audit,result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2))
    print(out)


if __name__=="__main__":
    main()
