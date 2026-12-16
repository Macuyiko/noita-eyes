import hashlib
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N929 = HERE.parent/"suffix_ring_short_sums"
VERIFY = HERE.parent/"suffix_ring_policy_subsets/check.py"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_bounds(eqs):
    def residence(a,b):
        return None if a==b else (a,b)
    edges = {}
    for item in eqs:
        a,_,c = item["left"]
        b,_,d = item["right"]
        for x,y,u,v in [(a,b,c,d),(c,a,d,b),(b,a,d,c),(a,c,b,d)]:
            p,q = residence(x,y),residence(u,v)
            edges.setdefault(p,set()).add(q)
            edges.setdefault(q,set()).add(p)
    def length(p,q):
        visited = set()
        new = {p}
        for distance in range(len(edges)+1):
            if q in new:
                return distance
            if not new:
                break
            visited |= new
            new = set.union(set(),*(edges.get(x,set()) for x in new))-visited
        return 83
    output = []
    for a,b in sorted(x for x in edges if x is not None and x[0]<x[1]):
        distance = length((a,b),None)
        sign = length((a,b),(b,a))
        allowed = []
        for x in range(1,83):
            if min(x,83-x)<=distance and min(2*x%83,-2*x%83)<=sign:
                allowed.append(x)
        if len(allowed)<82:
            output.append(dict(labels=[a,b],residues=allowed))
    return output


def main():
    result = read(HERE/"result.json")
    for name,h in result["hashes"].items():
        assert sha(ROOT/name)==h
    rows = read(ROOT/"data/corpus.json")["full"]
    assert sum(map(len,rows.values()))==1036
    eqs = read(N929/"result.json")["results"][-1]["equations"]
    h3 = [eq for eq in eqs if eq["policy"]==2]
    physical = runpy.run_path(str(VERIFY))["physical"]
    expected = [("drop_first",[["E4",69],["W4",72]],h3[1:],False),
                ("drop_last",[["E4",101],["W4",104]],h3[:-1],True)]
    cases = []
    for (name,removed,retained,pin),actual in zip(expected,result["cases"],strict=True):
        assert actual["label"]==name and actual["removed"]==removed and actual["equations"]==retained
        assert actual["orient"]==pin and actual["bounds"]==independent_bounds(retained)
        assert all(rows[panel][pos-2:pos+1]==tri for eq in retained
                   for (panel,pos),tri in zip(eq["cells"],[eq["left"],eq["right"]]))
        cp, boolean = actual["integer"], actual["boolean"]
        assert cp["log_sha256"]==sha(HERE/(name+"_cp.log"))
        assert boolean["cnf_sha256"]==sha(HERE/(name+"_sat.cnf"))
        assert boolean["log_sha256"]==sha(HERE/(name+"_sat.log"))
        record = dict(label=name, bounds=len(actual["bounds"]), integer=cp["status"], boolean=boolean["status"],
                      verified=False, witnesses=[])
        for method in [cp,boolean]:
            if "ring" not in method:
                continue
            score,support = physical(rows,method["ring"],eqs)
            got,input_support = physical(rows,method["ring"],retained)
            assert got==[0,0,32] and input_support==support
            record["witnesses"].append(dict(full_policy_scores=score,input_support=support))
        if boolean["status"]=="UNSAT":
            proof,log = HERE/(name+"_sat.drat"),HERE/(name+"_sat.verify.log")
            assert sha(proof)==boolean["proof_sha256"] and sha(log)==boolean["proof_log_sha256"]
            assert boolean["verified"]==any(line.strip()=="s VERIFIED" for line in log.read_text().splitlines())
            record["verified"] = boolean["verified"]
        cases.append(record)
    audit = dict(status="PASS",cases=cases,result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
