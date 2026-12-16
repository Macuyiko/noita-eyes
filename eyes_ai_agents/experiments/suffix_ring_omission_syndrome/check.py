import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expression(eq):
    counts = Counter()
    for (a,b,c),w in [(eq["left"],1),(eq["right"],-1)]:
        counts[c] += w
        counts[a] -= w
    return {c:v%P for c,v in counts.items() if v%P}


def combination(matrix, coeffs):
    acc = Counter()
    for i,w in coeffs:
        for c,v in matrix[i].items():
            acc[c] += w*v
    return {c:v%P for c,v in acc.items() if v%P}


def enumerate_weights(matrix,pol):
    m = len(matrix)
    left = pol["left_nullspace"]
    ordered = sorted(left,key=lambda a:sum(bool(v) for v in a),reverse=True)
    cert = [dict(c["weights"]) for c in pol["collisions"]]
    outcomes = []
    for k in range(4):
        consistent = 0
        for ids in itertools.combinations(range(m),k):
            for signs in itertools.product([1,-1],repeat=k):
                pairs = tuple(zip(ids,signs))
                if any(sum(v[i]*s for i,s in pairs)%P for v in ordered):
                    continue
                consistent += 1
                assert any(sum(v.get(i,0)*s for i,s in pairs)%P==0 for v in cert)
        outcomes.append(consistent)
    return outcomes


def main():
    result, extra = read(HERE/"result.json"),read(HERE/"packing.json")
    for root,r in [(ROOT,result),(HERE,extra)]:
        for name,digest in r["hashes"].items():
            assert sha(root/name)==digest
    raw = read(ROOT/"data/corpus.json")["full"]
    sources = read(HERE.parent/"suffix_ring_jump/sources.json")
    panels = [s["rows"] for s in sources]+[raw]
    exact_counts, components = [],[]
    algebra_checked = 0
    for rows,case,pairs in zip(panels,result["cases"],extra["groups"],strict=True):
        eqs = case["equations"]
        assert sum(map(len,rows.values()))==1036
        for e in eqs:
            for (name,t),tri in zip(e["cells"],[e["left"],e["right"]],strict=True):
                assert rows[name][t-2:t+1]==tri
        for p in case["policies"]:
            matrix = [expression(e) for e in eqs if p["mask"]>>e["policy"]&1]
            assert len(p["left_nullspace"])+p["rank"]==len(matrix)
            for v in p["left_nullspace"]:
                assert not combination(matrix,enumerate(v))
                algebra_checked += 1
            for c in p["collisions"]:
                a,b = c["labels"]
                assert a!=b and combination(matrix,c["weights"])=={a:82,b:1}
                algebra_checked += 1
        used = set()
        for i in pairs["certificate_indices"]:
            indices = {j for j,_ in case["policies"][-1]["collisions"][i]["weights"]}
            assert indices and not used&indices
            used |= indices
        assert pairs["lower_bound"]==len(pairs["certificate_indices"])
        joint = case["policies"][-1]
        candidates = enumerate_weights(list(map(expression,eqs)),joint)
        assert all(not r["relaxed_survivor"] for r in case["joint"]["search"])
        assert candidates==[r["consistent_examined"] for r in case["joint"]["search"]]
        exact_counts.append(candidates)
        groups = {i:{i} for i in range(P)}
        for c in joint["collisions"]:
            a,b = c["labels"]
            g = groups[a]|groups[b]
            for u in g:
                groups[u]=g
        components.append(sorted({tuple(sorted(g)) for g in groups.values() if len(g)>1},key=lambda x:(-len(x),x)))
    audit = dict(status="PASS",consistent_counts=exact_counts,algebra_certificates=algebra_checked,
                 forced_groups_at_zero=components,result_sha256=sha(HERE/"result.json"),
                 packing_sha256=sha(HERE/"packing.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(exact_counts,[list(map(len,groups)) for groups in components],algebra_checked)


if __name__=="__main__":
    main()
