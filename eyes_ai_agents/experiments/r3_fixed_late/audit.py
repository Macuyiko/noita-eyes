"""Independently replay each saved key and exhaust tiny exact models."""

import hashlib
import json
import re
from itertools import permutations, product
from pathlib import Path

from run import HERE, ROOT, cp_model, digest, make_model, plant
from tail import extend


def decode_positions(rows,root,map_,stride,width):
    n = len(root)
    output = []
    for row in rows:
        chart = [root.index(c) for c in range(n)]
        tape = []
        for card in row[1:]:
            h = chart[card]
            if h >= width:
                break
            tape.append(h)
            chart = [(p-stride) % n for p in chart] if h else [map_[p] for p in chart]
        output.append(tape)
    return output


def has_schedule(case,tapes):
    rows = case["rows"]
    t,c,u,a,b,third,_ = case["schedule"]
    event_at_third = False
    for row,tape in zip(rows,tapes,strict=True):
        if len(tape) < min(third,len(row)-1):
            return False
        initial = t < len(row) and row[t] == c
        for pos,h in enumerate(tape[:third],1):
            if pos == third:
                event_at_third |= h == 0
            else:
                wanted = pos == t and initial or pos == u and row[u] == (b if initial else a)
                if wanted != (h == 0):
                    return False
    return event_at_third


def check_keys(case,result,tag,extra):
    log = HERE/f"{tag}.log"
    if "log_sha256" in result:
        assert digest(log) == result["log_sha256"]
        start = re.search(r"Starting search at\s+([\d.]+)s",log.read_text(encoding="utf-8"))
        before = float(start[1]) if start else None
    else:
        before = None
    if result["key"] is None:
        assert result["status"] in {"UNKNOWN","INFEASIBLE"}
        return dict(status=result["status"],search_start_s=before)
    n,k,s,rows = (case[p] for p in ("n","k","s","rows"))
    root,inv = (result["key"][v] for v in ("root","gamma"))
    assert sorted(root) == sorted(inv) == list(range(n))
    fingerprint = hashlib.sha256(json.dumps(result["key"],sort_keys=True).encode()).hexdigest()
    assert fingerprint == result["freeze_sha256"]
    assert inv[0] in case["schedule"][-1]
    tapes = decode_positions(rows,root,inv,s,k)
    assert tapes == result["decoded"] and has_schedule(case,tapes)
    horizon = case["schedule"][5]+extra
    assert all(len(t) >= min(horizon,len(r)-1) for t,r in zip(tapes,rows,strict=True))
    observed = {c for row in rows for c in row[1:horizon+1]}
    summary = dict(status=result["status"],search_start_s=before,prefix_symbols=len(rows)*horizon,
                   unobserved_labels=n-len(observed),additional=[len(t)-horizon for t in tapes],landing=inv[0])
    if "real_root" in case:
        real = decode_positions(rows,case["real_root"],case["real_gamma"],s,k)
        assert real == case["real_tapes"] and has_schedule(case,real)
        summary["exact_key"] = root == case["real_root"] and inv == case["real_gamma"]
        summary["heads_equal"] = sum(a==b for x,y in zip(real,tapes,strict=True)
                                     for a,b in zip(x[:horizon],y[:horizon],strict=True))
    return summary


def check_tiny():
    n,k,end = 5,2,4
    src = [[0,0,4,2],[0,0,1,3],[0,0,4,4],[0,0,1,2]]
    orders = list(permutations(range(n)))
    counts = {"prefix_true":0,"tail_true":0,"key_pairs":0,"fixtures":0}
    for i in range(10):
        s = 2+i%2
        source = plant([8]*4,n,k,s,[2,4,3,3,2,end,[2,3,4]],src,116950+i)
        rows = source["rows"]
        if i%3 == 1:
            rows[1][5] = (rows[1][5]+1)%n
        if i%3 == 2:
            rows[1][4] = (rows[1][4]+1)%n
        found = [False,False]
        for q,m in product(orders,(v for v in orders if v[0] >= k)):
            counts["key_pairs"] += 1
            out = decode_positions(rows,q,m,s,k)
            if has_schedule(source,out):
                found[0] = True
                if all(len(v) >= end+2 for v in out):
                    found[1] = True
        models = [make_model(rows,n,k,s,source["schedule"]),extend(rows,n,k,s,source["schedule"],2)]
        for model,expected in zip(models,found,strict=True):
            if model is None:
                assert not expected
                continue
            solver = cp_model.CpSolver()
            solver.parameters.num_search_workers = 1
            code = solver.solve(model[0])
            assert code in (cp_model.INFEASIBLE,cp_model.OPTIMAL,cp_model.FEASIBLE)
            assert (code != cp_model.INFEASIBLE) == expected
        counts["fixtures"] += 1
        counts["prefix_true"] += found[0]
        counts["tail_true"] += found[1]
    assert 0 < counts["tail_true"] < counts["fixtures"]
    return counts


def main():
    files = {p:HERE/f"{p}.json" for p in ("result","tail")}
    raw = {k:json.loads(f.read_bytes()) for k,f in files.items()}
    for doc in raw.values():
        assert all(digest(ROOT/p) == h for p,h in doc["hashes"].items())
    initial = raw["result"]["cases"]
    eyes = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = [eyes["full"][p] for p in eyes["names"]]
    assert sum(map(len,rows)) == 1036
    summaries = {k:check_keys(x["case"],x["result"],k,0) for k,x in initial.items()}
    for key in ("eyes27","eyes37"):
        assert initial[key]["case"]["rows"] == rows
    tail = {k:check_keys(initial[k]["case"],r,"tail_"+k,raw["tail"]["extra"])
            for k,r in raw["tail"]["outcomes"].items()}
    out = dict(status="PASS",code_sha256=digest(Path(__file__)),
               inputs={k:digest(p) for k,p in files.items()},prefix=summaries,tail=tail,tiny=check_tiny())
    (HERE/"audit.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(out,flush=True)


if __name__ == "__main__":
    main()
