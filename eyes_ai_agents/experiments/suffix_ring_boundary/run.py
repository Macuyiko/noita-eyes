import hashlib
import json
import runpy
import sys
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CENTER = HERE.parent/"suffix_ring_centered_solver"
POLICY = HERE.parent/"suffix_ring_policy_subsets"
N929 = HERE.parent/"suffix_ring_short_sums"
N927 = HERE.parent/"suffix_ring_jump"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def projected(equations):
    graph = defaultdict(set)
    def node(a,b):
        return (a,b) if a!=b else (-1,-1)
    for eq in equations:
        a,_,c = eq["left"]
        b,_,d = eq["right"]
        for p,q in [((c,d),(a,b)),((c,a),(d,b)),((d,c),(b,a)),((a,c),(b,d))]:
            p,q = node(*p),node(*q)
            graph[p].add(q)
            graph[q].add(p)
    def bfs(start):
        radius = {start:0}
        queue = deque([start])
        while queue:
            p = queue.popleft()
            for q in graph.get(p,()):
                if q not in radius:
                    radius[q] = 1+radius[p]
                    queue.append(q)
        return radius
    def dist(k):
        return min(k%83,(-k)%83)
    anchor = bfs((-1,-1))
    bounds = []
    for a,b in sorted(graph):
        if a>=b:
            continue
        near_zero = anchor.get((a,b),83)
        near_neg = bfs((a,b)).get((b,a),83)
        vals = [r for r in range(1,83) if dist(r)<=near_zero and dist(2*r)<=near_neg]
        if len(vals)<82:
            bounds.append(dict(labels=[a,b],residues=vals))
    return bounds


def main():
    out = HERE/"result.json"
    assert not out.exists()
    prior = runpy.run_path(str(CENTER/"run.py"))
    proof = runpy.run_path(str(POLICY/"run.py"))
    data = read(N929/"result.json")["results"]
    source_file = N927/"sources.json"
    sources = read(source_file)
    corpus = ROOT/"data/corpus.json"
    target = read(corpus)["full"]
    assert all(sum(map(len,row.values()))==1036 for row in [target]+[s["rows"] for s in sources])
    expected = [[["E4",t],["W4",t+3]] for t in range(69,102)]
    cases = []
    for label,remove in [("drop_first",0),("drop_last",32)]:
        for i,deck in enumerate(data):
            full = [e for e in deck["equations"] if e["policy"]==2]
            assert [e["cells"] for e in full]==expected
            eqs = [e for j,e in enumerate(full) if j!=remove]
            bounds = projected(eqs)
            orient = i==2 and remove!=0
            if i<2:
                source = sources[i]
                model,ranks,_ = prior["build"](eqs,bounds,False)
                control = prior["validate_known"](source["rows"],source["ring"],eqs,model,ranks)
                assert all((control["rank"].index(a)-control["rank"].index(b))%83 in bnd["residues"]
                           for bnd in bounds for a,b in [bnd["labels"]])
            else:
                model,ranks,details = prior["build"](eqs,bounds,orient)
                cases.append(dict(label=label,removed=expected[remove],equations=eqs,bounds=bounds,orient=orient,
                                  cp=(model,ranks,details)))
    def prepare(case):
        label = case["label"]
        base = HERE/(label+"_sat")
        path = base.with_suffix(".cnf")
        clauses,meta = proof["encode"](case["equations"],case["bounds"],4,orient_h3=case["orient"])
        path.write_bytes(clauses)
        return path,meta
    def boolean(case,path,meta):
        label = case["label"]
        base = HERE/(label+"_sat")
        log = base.with_suffix(".log")
        exitcode = proof["guarded"]([sys.executable,"-B",str(POLICY/"run.py"),str(path),str(base)],log,60)
        record = dict(status="UNKNOWN_TIMEOUT" if exitcode is None else "WORKER_ERROR",
                      cnf=meta,cnf_sha256=sha(path),log_sha256=sha(log),exitcode=exitcode)
        if exitcode==0:
            record.update(read(base.with_suffix(".native.json")))
            if record["status"]=="UNSAT":
                drat = base.with_suffix(".drat")
                verify = base.with_suffix(".verify.log")
                code = proof["guarded"]([str(proof["TRIM"]),str(path),str(drat)],verify,60)
                record.update(verified=code==0 and "s VERIFIED" in verify.read_text(),
                              proof_sha256=sha(drat),proof_log_sha256=sha(verify))
            else:
                ring = record["ring"]
                assert prior["literal"](target,ring,case["equations"])
                record["assignment_sha256"] = sha(base.with_suffix(".assignment.json"))
        print(label,"Boolean",record["status"],record.get("verified"),flush=True)
        return record
    old_cnf = HERE/"drop_first_sat.cnf"
    old_log = HERE/"drop_first_sat.log"
    _,_,last_var,old_count = old_cnf.read_bytes().split(b"\n",1)[0].split()
    cases[0]["boolean"] = dict(status="UNKNOWN_TIMEOUT",exitcode=None,cnf_sha256=sha(old_cnf),
                              log_sha256=sha(old_log),old_finished_run=True,
                              cnf=dict(maximum=int(last_var),clauses=int(old_count)))
    path,meta = prepare(cases[1])
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = pool.submit(boolean,cases[1],path,meta)
        for case in cases:
            model,ranks,details = case.pop("cp")
            original = prior["HERE"]
            prior["solve"].__globals__["HERE"] = HERE
            try:
                case["integer"] = prior["solve"](case["label"]+"_cp",target,case["equations"],model,ranks,details)
                (HERE/(case["label"]+"_cp.json")).write_text(json.dumps(case["integer"],indent=2))
            finally:
                prior["solve"].__globals__["HERE"] = original
        cases[1]["boolean"] = pending.result()
    paths = [corpus,source_file,N929/"result.json",CENTER/"run.py",POLICY/"run.py",
             HERE/"run.py",HERE/"PLAN.md",HERE/"IMPLEMENTATION_CORRECTION.md",
             HERE/"context_failure_run.py",HERE/"drop_first_context_failure_cp.log",
             HERE/"drop_last_context_failure_cp.log",proof["TRIM"]]
    out.write_text(json.dumps(dict(cases=cases,pinned_controls=4,
                 key_hashes=[hashlib.sha256(bytes(s["ring"])).hexdigest() for s in sources],
                 hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),indent=2))


if __name__=="__main__":
    main()
