import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def audit_case(rows,eqs,case,source):
    locations = {(p,j):tuple(row[j-2:j+1]) for p,row in rows.items() for j in range(3,len(row))}
    pairs = [tuple(locations[tuple(x)] for x in t["cells"]) for t in eqs]
    literal = set(itertools.chain.from_iterable(pairs))
    endpoint_counts = Counter((a,c) for a,b,c in set(locations.values()))
    choices = sorted(w for w in literal if w[0]!=w[2] and endpoint_counts[w[0],w[2]]==1)
    assert [list(w) for w in choices]==case["available"]
    ids = {w:i for i,w in enumerate(choices)}
    modes = dict((tuple(r["chosen"]),r["certificate"]) for r in case["proofs"])
    assert len(modes)==len(case["proofs"])

    def linear_rows(selected):
        for a,b in pairs:
            vec = [0]*P
            for w,sign in ((a,1),(b,-1)):
                coeff = sign if ids.get(w) not in selected else sign*42
                vec[w[0]] -= coeff
                vec[w[2]] += coeff
            yield vec
        for j in selected:
            a,b,c = choices[j]
            vec = [0]*P
            vec[a] = vec[c] = 1
            vec[b] = -2
            yield vec

    for selected,c in modes.items():
        assert tuple(sorted(set(selected)))==selected and all(0<=j<len(choices) for j in selected)
        if c is None:
            continue
        rows_ = list(linear_rows(selected))
        combination = [0]*P
        expected_children = set()
        for j,w in c["weights"]:
            assert 0<=j<len(rows_) and 0<w<P
            for i,x in enumerate(rows_[j]):
                combination[i] += w*x
            if j<len(pairs):
                expected_children.update(ids[k] for k in pairs[j] if k in ids)
        expected = [0]*P
        x,y = c["pair"]
        assert x!=y
        expected[x],expected[y] = 1,P-1
        assert [x%P for x in combination]==expected
        assert sorted(expected_children-set(selected))==c["children"]

    def verify_cap(cap):
        visited = set()

        def visit(selected):
            if selected in visited:
                return
            visited.add(selected)
            certificate = modes[selected]
            assert certificate is not None
            if len(selected)<cap:
                for child in certificate["children"]:
                    visit(tuple(sorted((*selected,child))))
        visit(())
        return len(visited)

    for check in case["checks"]:
        if check["status"]=="COLLISIONS":
            assert verify_cap(check["limit"])==check["visited"]
        if check["status"]=="SURVIVES":
            selected = tuple(check["survivor"])
            assert len(selected)<=check["limit"] and selected in modes and modes[selected] is None
            # A pair is forced equal iff its unit difference is fixed at
            # zero by the row span. Reduce the system via column pivots.
            basis = {}
            for vec in linear_rows(selected):
                for i,other in basis.items():
                    v = vec[i]
                    if v:
                        vec = [(x-v*y)%P for x,y in zip(vec,other,strict=True)]
                pivot = next((i for i,x in enumerate(vec) if x%P),None)
                if pivot is not None:
                    inv = pow(vec[pivot]%P,-1,P)
                    basis[pivot] = [x*inv%P for x in vec]
            active = sorted({x for w in literal for x in w})
            for a,b in itertools.combinations(active,2):
                difference = [0]*P
                difference[a],difference[b] = 1,-1
                for p,row in basis.items():
                    x = difference[p]
                    if x:
                        difference = [(u-x*v)%P for u,v in zip(difference,row,strict=True)]
                assert any(difference)
    if source:
        rank = [source["ring"].index(x) for x in range(P)]
        book = set(source["codes"])
        selected = set()
        for a,b,c in locations.values():
            x,y,z = rank[a],rank[b],rank[c]
            full,half = (z-x)%P,(z-y)%P
            valid_half = half in book and (y-half)%P==x
            assert (full in book) != valid_half
            if valid_half and (a,b,c) in ids:
                selected.add(ids[a,b,c])
        assert sorted(selected)==case["control"]["skip_ids"]
        assert all(sum(a*b for a,b in zip(vec,rank,strict=True))%P==0 for vec in linear_rows(sorted(selected)))
    return dict(proofs_checked=len(modes),caps=[r["status"] for r in case["checks"]],
                cap_sizes=[r["visited"] for r in case["checks"]])


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,sha in result["hashes"].items():
        assert digest((ROOT/rel).read_bytes())==sha
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    target = read(ROOT/"data/corpus.json")["full"]
    eqs = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    assert [digest(bytes(s["ring"])) for s in sources]==result["key_hashes"]
    checks = [audit_case(rows,eqs,case,source) for rows,case,source in zip(
        [s["rows"] for s in sources]+[target], result["cases"], sources+[None],strict=True)]
    out = dict(status="PASS",checks=checks,result_sha256=digest(path.read_bytes()),
               checker_sha256=digest(Path(__file__).read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print(out)


if __name__=="__main__":
    main()
