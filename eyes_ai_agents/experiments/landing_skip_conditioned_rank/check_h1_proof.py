import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
old = runpy.run_path(str(HERE.parent/"landing_skip_hidden_modes/check.py"))
read,sha = old["read"],old["sha"]


def main():
    path = HERE/"h1.json"
    record = read(path)["outcome"]
    audit = read(HERE/"h1_audit.json")
    assert audit["status"]=="PASS" and audit["result_sha256"]==sha(path)
    assert record["status"]=="UNSAT_CANDIDATE" and not record["completions"]
    corpus = read(ROOT/"data/corpus.json")["full"]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    n,_,_,_,base,bank,_ = old["context"](corpus,ties,2)
    units = read(HERE/"chords_audit.json")["H1_new"]
    previous = read(HERE.parent/"landing_skip_hidden_modes/result.json")["target"]
    shared = [tuple(p["clause"]) for caps in previous for c in caps for p in c["fresh"]]
    original = read(HERE/"result.json")["target"][0][1]
    assert original["which"]==0 and original["status"]=="UNKNOWN_TIME"
    bank.update(shared)
    bank.update(tuple(p["clause"]) for p in original["new"])
    top = max(n+2*len(ties),max(abs(v) for c in record["extra"] for v in c))
    vn,cap = old["counter"](n,10)
    offset = top-n
    cap = [tuple(v+(offset if v>0 else -offset) if abs(v)>n else v for v in c) for c in cap]
    initial = base+list(map(tuple,units))+list(map(tuple,record["extra"]))+sorted(bank)+cap
    assert len(initial)==record["initial_clauses"]
    clauses = initial+[tuple(p["clause"]) for p in record["new"]]
    formula = HERE/"caph1_10_1.cnf"
    proof = HERE/"caph1_10_1.drat"
    for f in (formula,proof):
        assert sha(f)==record["verify"]["hashes"][f.name]
    header,*lines = formula.read_text(encoding="ascii").splitlines()
    assert header==f"p cnf {vn+offset} {len(clauses)}"
    assert [tuple(map(int,row.split())) for row in lines]==[c+(0,) for c in clauses]
    plain = HERE/"h1_plain.log"
    if b"s VERIFIED" not in plain.read_bytes():
        print("CNF AUDITED, PROOF UNVERIFIED")
        return
    checker = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
    result = dict(status="PASS",formula_sha256=sha(formula),proof_sha256=sha(proof),checker_sha256=sha(checker),
        log_sha256=sha(plain),clauses=len(clauses),
        hashes={str(f.relative_to(ROOT)):sha(f) for f in (path,HERE/"h1_audit.json",HERE/"PROOF_PLAN.md",
                 Path(__file__).resolve())})
    (HERE/"h1_proof_audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(result)


if __name__=="__main__":
    main()
