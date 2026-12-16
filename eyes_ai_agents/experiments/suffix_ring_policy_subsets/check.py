import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE/"corrected"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def physical(rows, ring, equations):
    assert sorted(ring)==list(range(83))
    pos = {code:i for i,code in enumerate(ring)}
    jumps = {}
    for name,row in rows.items():
        for t in range(3,len(row)):
            a,b,c = row[t-2:t+1]
            p = pos[a]
            d = 0
            while p!=pos[c]:
                p = (p+1)%83
                if ring[p]!=b:
                    d += 1
            for _ in range(d):
                p = (p-1)%83
                if ring[p]==b:
                    p = (p-1)%83
            assert ring[p]==a and 0<=d<82 and b!=c
            jumps[name,t] = d
    assert len(jumps)==1009
    successes = [0,0,0]
    for eq in equations:
        a,b = (tuple(x) for x in eq["cells"])
        successes[eq["policy"]] += jumps[a]==jumps[b]
    return successes,len(set(jumps.values()))


def verify_assignment(path, case):
    mask = case["mask"]
    assignment = OUT/f"policy{mask}.assignment.json"
    assert sha(assignment)==case["assignment_sha256"]
    signed = set(read(assignment))
    assert all(-x not in signed for x in signed)
    names = {}
    count = 0
    with path.open() as f:
        next(f)
        for line in f:
            if line.startswith("c "):
                _,i,name = line.split(maxsplit=2)
                if name.strip().startswith("rank_"):
                    names[name.strip()] = int(i)
            elif line.strip():
                literals = list(map(int,line.split()))
                assert literals.pop()==0 and any(x in signed for x in literals)
                count += 1
    assert count==case["cnf"]["clauses"] and len(names)==581
    expected = [sum(1<<b for b in range(7) if names[f"rank_{c}_{b}"] in signed) for c in range(83)]
    assert sorted(expected)==list(range(83))
    assert sorted(range(83),key=expected.__getitem__)==case["ring"]


def main():
    outcome = read(OUT/"result.json")
    for name,h in outcome["hashes"].items():
        assert sha(ROOT/name)==h
    cases = outcome["cases"]
    assert [c["mask"] for c in cases]==list(range(1,7))
    original = read(HERE/"result.json")
    assert sha(HERE/"invalid_export_run.py")==original["hashes"]["experiments/suffix_ring_policy_subsets/run.py"]
    rows = read(ROOT/"data/corpus.json")["full"]
    first = HERE.parent/"suffix_ring_short_sums"
    basis = read(first/"result.json")["results"][-1]["equations"]
    bounds = read(first/"chain.json")["outcomes"][-1]
    assert sum(map(len,rows.values()))==1036
    assert all(rows[n][t-2:t+1]==triple for eq in basis for (n,t),triple in zip(eq["cells"],[eq["left"],eq["right"]]))
    summary = {}
    counts = [31,32,33]
    for i,pin in enumerate(outcome["pin_checks"]):
        assert sha(OUT/f"pinned{i}.cnf")==pin["cnf_sha256"]
    for case in cases:
        mask = case["mask"]
        path = OUT/f"policy{mask}.cnf"
        assert sha(path)==case["cnf_sha256"] and sha(OUT/f"policy{mask}.log")==case["native_log_sha256"]
        head,body = path.read_bytes().split(b"\n",1)
        assert case["cnf"]["body_sha256"]==hashlib.sha256(body).hexdigest()
        assert head.split()[-2:]==[str(case["cnf"][k]).encode() for k in ["maximum","clauses"]]
        if case["status"]=="SAT":
            verify_assignment(path,case)
            score,support = physical(rows,case["ring"],basis)
            assert all(score[i]==counts[i] for i in range(3) if mask>>i&1)
            q = {c:p for p,c in enumerate(case["ring"])}
            if mask&4:
                assert q[26]==0 and q[57]==q[5]+1 and q[79]<q[5]<q[57]<q[63]
            else:
                assert q[0]==0
            for b in bounds[mask-1]["restricted"]:
                a,c = b["labels"]
                assert (q[a]-q[c])%83 in b["residues"]
            summary[mask] = dict(status="WITNESS",scores=score,input_support=support)
        elif case["status"]=="UNSAT":
            proof,log = OUT/f"policy{mask}.drat",OUT/f"policy{mask}.verify.log"
            assert sha(proof)==case["proof_sha256"] and sha(log)==case["proof_log_sha256"]
            assert case["verified"]==any(l.strip()=="s VERIFIED" for l in log.read_text().splitlines())
            summary[mask] = dict(status="VERIFIED_UNSAT" if case["verified"] else "NATIVE_UNSAT_UNVERIFIED")
        else:
            summary[mask] = dict(status=case["status"])
    prior_h2 = read(HERE.parent/"suffix_ring_jump/result.json")
    witness = next(c for c in prior_h2["cases"] if c["label"]=="target2")["ring"]
    scores,support = physical(rows,witness,basis)
    assert scores[1]==counts[1]
    if summary[2]["status"]!="WITNESS":
        summary[2] = dict(status="WITNESS",prior="N927",scores=scores,input_support=support,
                          new_run=summary[2]["status"])
    summary[7] = dict(status="VERIFIED_UNSAT",prior="N930")
    minimal = [mask for mask,r in summary.items() if r["status"]=="VERIFIED_UNSAT" and all(
        summary[m]["status"]=="WITNESS" for i in range(3) if mask>>i&1 and (m:=mask^(1<<i)))]
    out = dict(status="PASS",summary=summary,verified_inclusion_minimal_masks=minimal,
               result_sha256=sha(OUT/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2))
    print(out)


if __name__=="__main__":
    main()
