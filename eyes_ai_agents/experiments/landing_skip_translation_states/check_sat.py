import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RANK = HERE.parent/"landing_skip_sparse_modes"
verify_rank = runpy.run_path(str(RANK/"check.py"))["audit_case"]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    path = HERE/"sat.json"
    outcome = read(path)
    for rel,digest in outcome["hashes"].items():
        assert sha(ROOT/rel)==digest
    geometry = read(HERE/"audit.json")
    assert geometry["status"]=="PASS" and geometry["joint_sha256"]==sha(HERE/"joint.json")
    assert outcome["status"]=="UNKNOWN_TIME" and outcome["verify"] is None
    assert outcome["elapsed"]>=45 and outcome["witness"] is None
    rows = read(ROOT/"data/corpus.json")["full"]
    loc = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    raw = read(RANK/"result.json")["cases"][-1]["available"]
    modes = {tuple(v):i+1 for i,v in enumerate(raw)}
    n,m = len(modes),len(loc)
    flag = [n+2*m+i+1 for i in range(3)]
    expected = [[-flag[i] for i in range(3) if mask>>i&1] for mask in (3,5,6)]
    pairs = []
    for j,e in enumerate(loc):
        left,right = [tuple(rows[p][t-2:t+1]) for p,t in e["cells"]]
        positions = modes.get(left,0),modes.get(right,0)
        pairs.append(positions)
        f = flag[e["policy"]]
        expected.extend([[-f,-(n+2*j+1)],[-f,-(n+2*j+2)]])
        if all(positions):
            expected.append(sorted(set(-q for q in positions))+[f])
    assert outcome["extra"]==expected
    recorded = [dict(chosen=p["selected"],certificate=p["certificate"]) for p in outcome["fresh"]]
    detail = verify_rank(rows,loc,dict(available=raw,proofs=recorded,checks=[]),None)
    for p in outcome["fresh"]:
        clause = set()
        selected = {i+1 for i in p["selected"]}
        for row,_ in p["certificate"]["weights"]:
            if row>=m:
                clause.add(-(p["selected"][row-m]+1))
            else:
                a,b = pairs[row]
                pos,neg = n+2*row+1,n+2*row+2
                delta = int(a in selected)-int(b in selected)
                clause.update((pos,neg) if not delta else (-pos,) if delta>0 else (-neg,))
        assert sorted(clause,key=abs)==p["clause"]
    report = dict(status="PASS",result_sha256=sha(path),new_proofs=detail["proofs_checked"],
                  new_constraints=len(expected),checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"sat_audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")
    print(report)


if __name__=="__main__":
    main()
