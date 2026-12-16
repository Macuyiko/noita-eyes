import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
core = runpy.run_path(str(HERE/"run.py"))
old = core["old"]
read,sha = core["read"],core["sha"]


def main():
    path = HERE/"extension.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel)==digest
    projection = read(HERE/"result.json")
    persisted = read(HERE/"audit.json")
    assert persisted["status"]=="PASS" and persisted["result_sha256"]==sha(HERE/"result.json")
    assert persisted["new"]==len(projection["gained"])==57
    rows,ties = read(core["CORPUS"])["full"],read(core["TIES"])["retained"]
    windows = read(core["WINDOWS"])["cases"][-1]["windows"]
    case = core["prepare"](rows,ties,windows)
    n,words,_,_,_,_,condition = old["context"]["context"](rows,ties,2)
    omitted = set(range(1,n+1))-set(case["retained"])
    assert not any(abs(v) in omitted for c in case["clauses"] for v in c)
    fixed = read(core["PROJ"]/"result.json")["chosen"]
    assert case["clauses"][-1]==(-fixed,)
    count,raw = old["context"]["counter"](len(case["retained"]),11)
    def map_literal(x):
        v = abs(x)
        new = case["retained"][v-1] if v<=len(case["retained"]) else case["top"]+v-len(case["retained"])
        return new if x>0 else -new
    count += case["top"]-len(case["retained"])
    limit = [tuple(map_literal(v) for v in c) for c in raw]
    base = case["clauses"][:-1]+list(map(tuple,projection["gained"]))+limit+[(-fixed,)]
    response = result["response"]
    assert response["polarity"]==-1 and len(base)==response["initial"]
    for c in response["proofs"]:
        actual = old["force_rows"](rows,ties,windows,words,c,condition,omitted)
        assert list(actual)==c["clause"] and actual not in base
        base.append(actual)
    if response["status"]=="VERIFIED_UNSAT":
        proof = response["verify"]
        first,second = proof["binary"],proof["comparison"]
        assert first["counts"]==second["counts"] and proof["verified"]
        for name,digest in proof["hashes"].items():
            with (HERE/name).open("rb") as handle:
                assert hashlib.file_digest(handle,"sha256").hexdigest()==digest
        stem = response["name"]
        lines = (HERE/f"{stem}.cnf").read_text(encoding="ascii").splitlines()
        assert lines[0]==f"p cnf {count} {len(base)}"
        assert [tuple(map(int,line.split())) for line in lines[1:]]==[c+(0,) for c in base]
        assert b"s VERIFIED" in (HERE/f"{stem}.log").read_bytes() and proof["check"]["exitcode"]==0
    answer = dict(status="PASS",outcome=response["status"],added=57,checked=len(response["proofs"]),
                  result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"extension_audit.json").write_text(json.dumps(answer,indent=2)+"\n",encoding="ascii")
    print(answer)


if __name__=="__main__":
    main()
