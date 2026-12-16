import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHORD = HERE.parent/"landing_skip_chord_logs"
CERTS = runpy.run_path(str(CHORD/"check_combined.py"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def main():
    path = HERE/"result.json"
    results = read(path)
    for rel,digest in results["hashes"].items():
        assert sha(ROOT/rel)==digest
    target = read(ROOT/"data/corpus.json")["full"]
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    old = read(HERE.parent/"landing_skip_sparse_modes/result.json")
    logs,auth = read(CHORD/"result.json"),read(CHORD/"audit.json")
    assert auth["result_sha256"]==sha(CHORD/"result.json") and auth["status"]=="PASS"
    assert [hashlib.sha256(bytes(s["ring"])).hexdigest() for s in sources]==results["key_hashes"]
    audits = []
    for rows,r,o,l,a,s in zip([p["rows"] for p in sources]+[target],results["cases"],old["cases"],
            logs["cases"],auth["cases"],sources+[None],strict=True):
        assert sum(map(len,rows.values()))==1036 and r["benchmark"]["cases"]==96
        assert r["max_reduced_width"]<=r["free"]+15
        detail = CERTS["check"](rows,ties,r,o,l,a,s)
        detail["width"] = r["max_reduced_width"]
        detail["cached"] = r["reused"]
        detail["new_rank_evaluations"] = r["evaluations"]
        audits.append(detail)
    out = dict(status="PASS",cases=audits,result_sha256=sha(path),
               checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print(out)


if __name__=="__main__":
    main()
