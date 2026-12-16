import itertools
import json
from collections import defaultdict
from pathlib import Path

from pysat.solvers import Solver

from hh_proof import formula as hh
from mirror_proof import build as mixed
from proof import CORPUS,HERE,ROOT,encode,read,sha,verify_archive


def key(edges):
    return min(tuple(sorted((p[a],p[b],flag) for a,b,flag in edges))
               for p in itertools.permutations(range(4)))


def catalogue():
    arcs = list(itertools.permutations(range(4),2))
    allowed = set()
    for (a,b),(c,d) in itertools.combinations(arcs,2):
        if a==c or (a,b)==(d,c):
            continue
        for x,y in itertools.product(range(2),repeat=2):
            allowed.add(key(((a,b,x),(c,d,y))))
    return allowed


def perm(third):
    chart = third+[0]*(41-len(third))
    result = []
    for u,s in enumerate(chart):
        a,b = 2*u+1,2*u+2
        p = list(range(83))
        p[s],p[a],p[b] = b,s,a
        result.append(p)
    return result


def trace(deck,word,book):
    assert sorted(deck)==list(range(83)) and all(0<=u<41 for u in word)
    output = []
    for u in word:
        output.append(deck[2*u+1])
        deck = [deck[x] for x in book[u]]
    return output


def reflect_check(first,second,swap):
    for u in range(41):
        image = u^2 if swap and u<4 else u
        slots = {0:0}
        for i in range(41):
            j = i^2 if swap and i<4 else i
            slots[2*j+1],slots[2*j+2] = 2*i+2,2*i+1
        p,q = first[u],second[image]
        assert all(p[slots[q[x]]]==slots[x] for x in range(83))
        assert p[slots[2*image+1]]==2*u+1


def equal_shape(values):
    seen = {}
    return tuple(seen.setdefault(x,len(seen)) for x in values)


def check_tiny(third,book):
    n = len(third)
    count = 0
    for size in range(1,5):
        observed = set()
        for word in itertools.product(range(n+size),repeat=size):
            listed = list(dict.fromkeys(x for x in word if x>=n))
            if listed!=list(range(n,n+len(listed))):
                continue
            observed.add(equal_shape(trace(list(range(83)),word,book)))
        options = {equal_shape(word) for word in itertools.product(range(size),repeat=size)}
        for shape in options:
            _,clauses = encode(shape,third,False)
            with Solver(name="g4",bootstrap_with=clauses) as search:
                assert search.solve()==(shape in observed)
            count += 1
    return count


def check_formula(record,tag,top,clauses):
    assert record["status"]=="VERIFIED_UNSAT"
    assert record["clauses"]==len(clauses) and record["vars"]==top
    for name,expected in record["files"].items():
        assert sha(HERE/name)==expected
    cnf,drat,log = (HERE/(tag+s) for s in (".cnf",".drat",".audit.log"))
    with cnf.open(encoding="ascii") as stream:
        assert stream.readline().strip()==f"p cnf {top} {len(clauses)}"
        for line,recorded in zip(stream,clauses,strict=True):
            assert list(map(int,line.split()))==[*recorded,0]
    assert verify_archive(cnf,drat,log)
    return sha(log)


def checksums(record):
    for path,digest in record["hashes"].items():
        if path==CORPUS.name:
            file = CORPUS
        else:
            file = ROOT/path if "/" in path else HERE/path
        assert sha(file)==digest


def main():
    files = [HERE/name for name in ("result.json","proofs.json","mirror.json","mirror_proofs.json","hh_proofs.json")]
    result,proofs,mirror,mirror_tests,hh_tests = map(read,files)
    for artifact in (result,proofs,mirror,mirror_tests,hh_tests):
        checksums(artifact)
    raw = read(CORPUS)["full"]
    n = len(raw["W3"])
    body = raw["W3"][3:]
    assert n==124 and sum(map(len,raw.values()))==1036
    found = set()
    expected = {p["name"]:p for p in proofs["cases"]}
    verified = []
    tiny = 0
    for item in result["cases"]:
        name,third = item["name"],item["third"]
        edges = [(u,(z-1)//2,1-z%2) for u,z in enumerate(third) if z]
        assert len(edges)==2 and key(edges) not in found
        found.add(key(edges))
        book = perm(third)
        tiny += check_tiny(third,book)
        plant = item["source"]
        for model in (plant,item["pinned"],item["blind"]):
            assert trace(model["deck"],model["word"],book)==plant["body"]
        assert len(plant["body"])==len(body)
        for mode in ("pinned","blind","eyes"):
            assert sha(HERE/(f"{name}_{mode}.log"))==item[mode]["log_sha256"]
        accepted = []
        if name in expected:
            assert expected[name]["positive"]["status"]=="SAT"
            accepted = [p for p in expected[name]["tests"] if p["status"]=="VERIFIED_UNSAT"]
        if accepted:
            proof, = accepted
            assert item["eyes"]["status"]=="INFEASIBLE"
            a,b = proof["interval"]
            log = check_formula(proof,proof["tag"],*encode(raw["W3"][a:b],third,proof["cap"]))
            interval = [a,b]
            coupled = False
        else:
            interval = [3,n]
            coupled = True
            if name=="disjoint_HT":
                assert third==[3,0,8,0] and item["eyes"]["status"]=="UNKNOWN"
                assert mirror["eyes"]["status"]=="INFEASIBLE"
                reflect_check(book,book,True)
                for label in ("pinned","blind","eyes"):
                    assert sha(HERE/(f"mirror_{label}.log"))==mirror[label]["log_sha256"]
                for label in ("pinned","blind"):
                    assert trace(mirror[label]["forward"]["deck"],mirror[label]["forward"]["word"],book)==plant["body"]
                    assert trace(mirror[label]["backward"]["deck"],mirror[label]["backward"]["word"],book)==plant["body"][::-1]
                proof, = (p for p in mirror_tests["cases"] if p["status"]=="VERIFIED_UNSAT")
                assert mirror_tests["control"]["status"]=="SAT"
                log = check_formula(proof,f"mirror_{int(proof['cap'])}",*mixed(body,proof["cap"]))
            else:
                assert name=="disjoint_HH" and third==[3,0,7,0]
                reflect_check(book,perm([4,0,8,0]),False)
                assert hh_tests["control"]["status"]=="SAT"
                log = check_formula(hh_tests["actual"],"hh_bidi",*hh(body))
        verified.append(dict(name=name,interval=interval,coupled=coupled,log_sha256=log))
        print(verified[-1],flush=True)
    assert found==catalogue() and len(verified)==10
    report = dict(status="PASS",cases=verified,tiny_profiles=tiny,hashes={
        p.name:sha(p) for p in (*files,Path(__file__))})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
