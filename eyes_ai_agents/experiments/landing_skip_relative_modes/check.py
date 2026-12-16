import hashlib
import itertools
import json
import runpy
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"landing_skip_low_rank"
LOG = HERE.parent/"landing_skip_chord_logs"
SPARSE = HERE.parent/"landing_skip_sparse_modes"
verify_rank = runpy.run_path(str(SPARSE/"check.py"))["audit_case"]
counter = runpy.run_path(str(PRIOR/"check_clauses.py"))["independent_counter"]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel)==digest
    assert read(PRIOR/"audit.json")["result_sha256"]==sha(PRIOR/"result.json")
    rows = read(ROOT/"data/corpus.json")["full"]
    loc = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    ties = [tuple(tuple(rows[p][j-2:j+1]) for p,j in e["cells"]) for e in loc]
    old = read(SPARSE/"result.json")["cases"][-1]
    mode_id = {tuple(w):i+1 for i,w in enumerate(old["available"])}
    n,m = len(mode_id),len(ties)
    start = n+2*m
    records = read(PRIOR/"result.json")["cases"][-1]["proofs"]
    clauses = []
    for j,(left,right) in enumerate(ties):
        variables = sorted({mode_id.get(w,0) for w in (left,right)}-{0})
        pos,neg = n+2*j+1,n+2*j+2
        for chosen in sorted(itertools.chain.from_iterable(itertools.combinations(variables,k)
                             for k in range(len(variables)+1)),
                             key=lambda c:tuple(x in c for x in variables)):
            opposite = tuple(-x if x in chosen else x for x in variables)
            diff = int(mode_id.get(left) in chosen)-int(mode_id.get(right) in chosen)
            clauses.extend(((*opposite,pos if diff>0 else -pos),(*opposite,neg if diff<0 else -neg)))
    log = read(LOG/"result.json")["cases"][-1]["candidates"]
    for table in read(LOG/"audit.json")["cases"][-1]["tables"]:
        scope = sorted(mode_id[tuple(log[id_])] for id_ in table["flags"])
        valid = {frozenset(mode_id[tuple(log[i])] for i in v) for v in table["masks"]}
        for bits in itertools.product((0,1),repeat=len(scope)):
            chosen = frozenset(v for v,b in zip(scope,bits,strict=True) if b)
            if chosen not in valid:
                clauses.append(tuple(-v if v in chosen else v for v in scope))
    assert len(clauses)==result["base_clauses"]

    def block(modes,cert):
        selected = {i+1 for i in modes}
        cl = set()
        for row,_ in cert["weights"]:
            if row>=m:
                cl.add(-(modes[row-m]+1))
            else:
                left,right = [mode_id.get(w,0) in selected for w in ties[row]]
                pos,neg = n+2*row+1,n+2*row+2
                if left==right:
                    cl |= {pos,neg}
                else:
                    cl.add(-pos if left else -neg)
        return tuple(sorted(cl,key=abs))

    bank = {block(p["selected"],p["rule"]["rank"]) for p in records if p["rule"].get("rank") is not None}
    assert len(bank)==result["starting_rank_clauses"]
    checks = []
    for index,case in enumerate(result["cases"],6):
        cap = case["cap"]
        assert cap==index
        new = case["fresh"]
        rank_proofs = [dict(chosen=p["selected"],certificate=p["certificate"]) for p in new]
        if case["witness"] is not None:
            rank_proofs.append(dict(chosen=case["witness"],certificate=None))
            survivor = [dict(status="SURVIVES",limit=cap,survivor=case["witness"],visited=len(new)+1)]
        else:
            survivor = []
        verify_rank(rows,loc,dict(available=old["available"],proofs=rank_proofs,checks=survivor),None)
        for p in new:
            clause = block(p["selected"],p["certificate"])
            assert list(clause)==p["clause"] and clause not in bank
        if case["status"]=="VERIFIED_UNSAT":
            cnf = HERE/f"cap{cap}.cnf"
            proof = HERE/f"cap{cap}.drat"
            assert case["verify"]["verified"]
            for filename,digest in case["verify"]["hashes"].items():
                assert sha(HERE/filename)==digest
            header,*dimacs = cnf.read_text(encoding="ascii").splitlines()
            clauses_in = [tuple(map(int,line.split())) for line in dimacs]
            assert all(c[-1]==0 for c in clauses_in)
            nv,limits = counter(n,cap)
            limits = [tuple((i+start-n if i>0 else i-start+n) if abs(i)>n else i for i in c) for c in limits]
            expected = clauses+sorted(bank)+limits+[tuple(p["clause"]) for p in new]
            assert [c[:-1] for c in clauses_in]==expected
            assert header==f"p cnf {nv+start-n} {len(expected)}"
            checker = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
            output = subprocess.run([str(checker),str(cnf),str(proof)],capture_output=True,check=True,timeout=45)
            assert b"s VERIFIED" in output.stdout
        bank.update(tuple(p["clause"]) for p in new)
        checks.append(dict(cap=cap,status=case["status"],new=len(new),total_rank=len(bank)))
    out = dict(status="PASS",result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()),checks=checks)
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print(out)


if __name__=="__main__":
    main()
