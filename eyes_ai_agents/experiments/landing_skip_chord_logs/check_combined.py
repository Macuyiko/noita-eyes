import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent/"landing_skip_sparse_modes"
verify_rank = runpy.run_path(str(BASE/"check.py"))["audit_case"]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(raw, ties, answer, old, log, audit, source):
    ids = {tuple(w):j for j,w in enumerate(old["available"])}
    log_ids = {i:ids[tuple(log["candidates"][i])] for i in log["tied"]}
    masks = [({log_ids[i] for i in t["flags"]},[{log_ids[i] for i in m} for m in t["masks"]])
             for t in audit["tables"]]
    records = {tuple(r["selected"]):r["rule"] for r in answer["proofs"]}
    assert len(records)==len(answer["proofs"])
    additions = {}
    linear_checks = []
    for mode,rule in records.items():
        if "rank" in rule:
            assert all(set(mode)&ids in options for ids,options in masks)
            linear_checks.append(dict(chosen=mode, certificate=rule["rank"]))
            if rule["rank"] is not None:
                additions[mode] = [[i] for i in rule["rank"]["children"]]
            continue
        ids_here,options = masks[rule["table"]]
        chosen = set(mode)&ids_here
        assert chosen not in options
        observed = [set(a) for a in rule["additions"]]
        valid = [opt-chosen for opt in options if opt>=chosen]
        assert all(branch and branch in valid for branch in observed)
        assert all(any(branch<=v for branch in observed) for v in valid)
        additions[mode] = rule["additions"]
    for check in answer["checks"]:
        if check["status"]=="EXCLUDED":
            reached = set()
            queue = [()]
            while queue:
                at = queue.pop()
                if at in reached:
                    continue
                reached.add(at)
                for extra in additions[at]:
                    if len(at)+len(extra)<=check["cap"]:
                        queue.append(tuple(sorted((*at,*extra))))
            assert len(reached)==check["visited"]
    special = [dict(status="SURVIVES",limit=c["cap"],survivor=c["survivor"],visited=c["visited"])
               for c in answer["checks"] if c["status"]=="SURVIVES"]
    linear = verify_rank(raw,ties,dict(available=old["available"],proofs=linear_checks,
        checks=special,control=old["control"]),source)
    return dict(results=[r["status"] for r in answer["checks"]],
                nodes=[r["visited"] for r in answer["checks"]],
                linear_proofs=linear["proofs_checked"],table_proofs=len(records)-len(linear_checks))


def main():
    path = HERE/"combined.json"
    results = read(path)
    for rel,digest in results["hashes"].items():
        assert sha(ROOT/rel)==digest
    target = read(ROOT/"data/corpus.json")["full"]
    src = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    old,logs,audit = read(BASE/"result.json"),read(HERE/"result.json"),read(HERE/"audit.json")
    assert audit["result_sha256"]==sha(HERE/"result.json") and audit["status"]=="PASS"
    cases = [check(rows,ties,c,o,l,a,s) for rows,c,o,l,a,s in zip(
        [s["rows"] for s in src]+[target], results["cases"],old["cases"],logs["cases"],audit["cases"],
        src+[None],strict=True)]
    out = dict(status="PASS",cases=cases,combined_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"combined_audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print(out)


if __name__=="__main__":
    main()
