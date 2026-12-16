import itertools
import json
import subprocess
from collections import Counter
from pathlib import Path

from pysat.solvers import Solver

from proof import CHECKER,CORPUS,HERE,ROOT,cnf,read,sha


def cipher(deck,word,side):
    key = [3 if side=="head" else 4]+[0]*40
    permutation = []
    for u,z in enumerate(key):
        x,y = 2*u+1,2*u+2
        operation = list(range(83))
        operation[x],operation[y],operation[z] = z,x,y
        permutation.append(operation)
    out = []
    for u in word:
        out.append(deck[2*u+1])
        deck = [deck[a] for a in permutation[u]]
    return out


def pattern(sequence):
    return tuple(sequence.index(value) for value in sequence)


def check_small():
    checked = 0
    for n in range(1,6):
        possible_patterns = {pattern(list(word)) for word in itertools.product(range(n),repeat=n)}
        for side in ("head","tail"):
            valid = set()
            for word in itertools.product(range(n+2),repeat=n):
                generic = list(dict.fromkeys(a for a in word if a>=2))
                if generic==list(range(2,len(generic)+2)):
                    valid.add(pattern(cipher(list(range(83)),word,side)))
            for shape in possible_patterns:
                _,clauses = cnf(shape,side)
                with Solver(name="g4",bootstrap_with=clauses) as sat:
                    assert sat.solve()==(shape in valid)
                checked += 1
    return checked


def replay_known(record,body,side):
    assert sorted(record["deck"])==list(range(83))
    assert len(record["word"])==len(body)
    assert cipher(record["deck"],record["word"],side)==body


def main():
    body = read(CORPUS)["full"]["W3"]
    full_path,shrink_path,proof_path = (HERE/n for n in ("result.json","shrink.json","proofs.json"))
    full,smaller,proofs = map(read,(full_path,shrink_path,proof_path))
    for item in (full,proofs):
        assert all(sha(ROOT/path)==digest for path,digest in item["hashes"].items())
    dependencies = (CORPUS,full_path,HERE/"PROOF_PLAN.md",HERE/"shrink.py")
    assert smaller["hashes"]=={p.name:sha(p) for p in dependencies}
    records = []
    for initial,cut,witness in zip(full["cases"],smaller["cases"],proofs["cases"],strict=True):
        side = initial["side"]
        assert side==cut["side"]==witness["side"]
        plant = initial["source"]
        src = plant["body"]
        for row in (plant,initial["pinned"],initial["blind"]):
            replay_known(row,src,side)
        for label in ("pinned","blind","eyes"):
            assert sha(HERE/(f"{side}_{label}.log"))==initial[label]["log_sha256"]
        assert initial["eyes"]["status"]=="INFEASIBLE"
        assert initial["blind"]["branches"]>0
        assert len(witness["attempts"])==1
        accepted = witness["attempts"][0]
        assert accepted["status"]=="VERIFIED_UNSAT" and not accepted["cap"]
        start,end = accepted["interval"]
        assert [start,end]==cut["interval"]
        for a,b in ((start+1,end),(start,end-1)):
            row, = (x for x in cut["all"] if x["interval"]==[a,b])
            replay_known(row,body[a:b],side)
            assert sha(HERE/(f"{side}_{a}_{b}.log"))==row["log_sha256"]
        for path,marker in accepted["files"].items():
            assert sha(HERE/path)==marker
        tag = accepted["case"]
        dimacs,cert = (HERE/(tag+suffix) for suffix in (".cnf",".drat"))
        p,clauses = cnf(body[start:end],side)
        if len(clauses)!=accepted["clauses"] or p!=accepted["vars"]:
            raise AssertionError("archived CNF differs from its encoding")
        with dimacs.open("r",encoding="ascii") as handle:
            assert handle.readline().strip()==f"p cnf {p} {len(clauses)}"
            for line, c in zip(handle,clauses,strict=True):
                assert list(map(int,line.split()))==[*c,0]
        check = subprocess.run([str(CHECKER),str(dimacs),str(cert),"-I","-w","-t","30"],
                               capture_output=True,timeout=45)
        assert check.returncode==0 and b"s VERIFIED" in check.stdout
        replay_log = HERE/(tag+".audit.log")
        replay_log.write_bytes(check.stdout+check.stderr)
        predictors = Counter(body[start:end])
        records.append(dict(side=side,interval=[start,end],different_input_patterns=(
            pattern(initial["blind"]["word"])!=pattern(plant["word"])),
            labels=len(predictors),proof_log_sha256=sha(replay_log),
            solver_search=dict(blind=initial["blind"]["branches"],eyes=initial["eyes"]["branches"])))
    checked = dict(status="PASS",cases=records,small_exhaustive=check_small(),hashes={
        p.name:sha(p) for p in (full_path,shrink_path,proof_path,Path(__file__))})
    (HERE/"audit.json").write_text(json.dumps(checked,indent=2)+"\n",encoding="utf-8")
    print(records,checked["small_exhaustive"])


if __name__=="__main__":
    main()
