"""Check every saved model and exhaust tiny physical root/map pairs."""

import json
import random
import re
from collections import Counter
from itertools import permutations,product
from pathlib import Path

import pycryptosat

from encode import CORPUS,HERE,ROOT,TRANSPORT,digest,model,tape_tree
from launch import selected


def physical(rows,root,forward,k,s):
    inverse = [forward.index(x) for x in range(len(forward))]
    out = []
    for row in rows:
        chart = list(root)
        heads = []
        for card in row[1:]:
            h = chart.index(card)
            if h>=k:
                break
            heads.append(h)
            chart = chart[s:]+chart[:s] if h else [chart[i] for i in inverse]
        out.append(heads)
    return out


def emit(tapes,root,forward,s):
    result = []
    order = [forward.index(i) for i in range(len(forward))]
    for tape in tapes:
        q = list(root)
        out = [0]
        for h in tape:
            out.append(q[h])
            q = q[s:]+q[:s] if h else [q[i] for i in order]
        result.append(out)
    return result


def tiny():
    rng = random.Random(117701)
    n,k=5,2
    domains = {i:(1<<n)-1 for i in range(n)}
    charts = list(permutations(range(n)))
    keys = sat_models = negatives = 0
    for j in range(12):
        s,d = 2+j%2,2+j%3
        trigger = [g for g in charts if g[0]==d]
        tapes = [(1,0,1,1,0),(1,1,0,1,0),(1,1,0,0,1)]
        sample = emit(tapes,rng.choice(charts),rng.choice(trigger),s)
        if j%3==1:
            sample[j%3][3] = (sample[j%3][3]+1)%n
        if j%3==2:
            sample[j%3][5] = (sample[j%3][5]+2)%n
        physically_possible = set()
        for q,g in product(charts,trigger):
            tape = physical(sample,q,g,k,s)
            if tape==[list(t) for t in tapes]:
                physically_possible.add((q,g))
            keys += 1
        cnf,meta = model(sample,tape_tree(tapes),n,k,s,1<<d,domains)
        sumbit = pycryptosat.Solver(threads=1)
        sumbit.add_clauses([list(row) for row in cnf.data])
        counted = set()
        while True:
            yes,assignment = sumbit.solve()
            if not yes:
                assert yes is False
                break
            root,phi = (selected(meta[x],assignment) for x in ("root","gamma"))
            literal = tuple({p:c for c,p in root.items()}[i] for i in range(n))
            gamma = tuple(phi[i] for i in range(n))
            assert (literal,gamma) not in counted
            counted.add((literal,gamma))
            for clause in cnf.data:
                assert any(bool(assignment[abs(v)])==(v>0) for v in clause)
            acquire = [meta["root"][c][p] for c,p in root.items()]+[meta["gamma"][c][p] for c,p in phi.items()]
            sumbit.add_clause([-v for v in acquire])
        assert counted==physically_possible
        sat_models += len(counted)
        negatives += not counted
    assert sat_models and negatives
    return dict(physical_pairs=keys,sat_keys=sat_models,negative_fixtures=negatives)


def audit_formula(i,meta,assignment):
    file = HERE/f"plant{i}.cnf"
    assert digest(file)==meta["cnf_sha256"] and file.stat().st_size==meta["bytes"]
    lines = 0
    with file.open("rb") as stream:
        header = stream.readline().split()
        assert [int(x) for x in header[2:]]==[meta["variables"],meta["clauses"]]
        for line in stream:
            row = list(map(int,line.split()))
            assert row[-1]==0
            assert any(bool(assignment[abs(v)])==(v>0) for v in row[:-1])
            lines += 1
    assert lines==meta["clauses"]
    return lines


def model_log(path):
    text = path.read_text(encoding="utf-8",errors="replace")
    markers = re.findall(r"\bconfl(?:icts)?\s*[:=]\s*([0-9,']+)",text)
    numeric = [int(x.replace(",","").replace("'","")) for x in markers]
    return dict(max_conflicts=max(numeric,default=None),search_statistics="[search]" in text,
                has_restarts="[restart]" in text,log_lines=len(text.splitlines()))


def main():
    path = HERE/"result.json"
    receipts = json.loads(path.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in receipts["hashes"].items())
    root_path = HERE/"root_only.json"
    root_receipt = json.loads(root_path.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in root_receipt["hashes"].items())
    partial_path = HERE/"partial_root.json"
    partial_receipt = json.loads(partial_path.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in partial_receipt["hashes"].items())
    data = json.loads(CORPUS.read_bytes())
    assert sum(map(len,data["full"].values()))==1036
    plants = json.loads((TRANSPORT/"result.json").read_bytes())["controls"][:2]
    summary = []
    clauses = 0
    for entry,f in zip(receipts["records"],plants,strict=True):
        i = entry["case"]
        meta_path = HERE/f"plant{i}_meta.json"
        assert digest(meta_path)==entry["meta_sha256"]
        meta = json.loads(meta_path.read_bytes())
        assert meta["training"]==list(range(7)) and meta["reserve"]==[7,8]
        values = {}
        for mode in ("pinned","blind"):
            r = entry[mode]
            info = HERE/f"plant{i}_{mode}.json"
            log = HERE/f"plant{i}_{mode}.log"
            assert digest(log)==r["log_sha256"]
            q = dict(status=r["status"],logs=model_log(log))
            if r["status"]!="PARENT_CAP":
                assert digest(info)==r["artifact_sha256"]
                assert json.loads(info.read_bytes())["status"]==r["status"]
                assert r["workers"]==(1 if mode=="pinned" else 16)
                assert (r["assumptions"]>0)==(mode=="pinned")
                q["native_seconds"] = r["native_seconds"]
            if r["key"]:
                a_file = HERE/f"plant{i}_{mode}.model"
                assert digest(a_file)==r["assignment_sha256"]
                model_bytes = a_file.read_bytes()
                assert len(model_bytes)==meta["variables"]+1
                clauses += audit_formula(i,meta,model_bytes)
                key_path = HERE/f"plant{i}_{mode}_key.json"
                assert digest(key_path)==r["key_sha256"]
                assert r["key"]==json.loads(key_path.read_bytes())
                root,gamma = (r["key"][x] for x in ("root","gamma"))
                assert sorted(root)==sorted(gamma)==list(range(83)) and gamma[0]==meta["d"]
                assert all(root[p]==c for c,p in selected(meta["root"],model_bytes).items())
                assert all(gamma[i]==p for i,p in selected(meta["gamma"],model_bytes).items())
                out = physical(f["rows"],root,gamma,meta["k"],meta["s"])
                assert all(len(out[p])==len(f["tapes"][p]) for p in meta["training"])
                assert all([(h==0) for h in out[p]]==[(h==0) for h in f["tapes"][p]] for p in meta["training"])
                assert [out[p] for p in meta["reserve"]]==r["reserve"]
                assert r["reserve_correct"]==sum(a==b for p in meta["reserve"] for a,b in zip(out[p],f["tapes"][p]))
                if mode=="pinned":
                    assert out==f["tapes"] and r["reserve_correct"]==232
            values[mode] = q
        supplied = root_receipt["records"][i]
        root_log = HERE/f"root_only_{i}.log"
        assert digest(root_log)==supplied["log_sha256"]
        root_result = dict(status=supplied["status"],logs=model_log(root_log))
        if supplied["status"]!="PARENT_CAP":
            assert supplied["map_pins"]==0 and supplied["root_pins"]==len(meta["root"])
            assert digest(HERE/f"root_only_{i}_result.json")==supplied["artifact_sha256"]
            root_result["native_seconds"] = supplied["native_seconds"]
        if supplied["key"]:
            model_path = HERE/f"root_only_{i}.model"
            assert digest(model_path)==supplied["model_sha256"]
            assert digest(HERE/f"root_only_{i}_key.json")==supplied["key_sha256"]
            wire = model_path.read_bytes()
            assert len(wire)==meta["variables"]+1
            clauses += audit_formula(i,meta,wire)
            root,gamma = (supplied["key"][x] for x in ("root","gamma"))
            assert root==f["root"] and sorted(gamma)==list(range(83)) and gamma[0]==meta["d"]
            assert all(root[p]==c for c,p in selected(meta["root"],wire).items())
            assert all(gamma[p]==c for p,c in selected(meta["gamma"],wire).items())
            actual = physical(f["rows"],root,gamma,meta["k"],meta["s"])
            assert all([h==0 for h in actual[p]]==[h==0 for h in f["tapes"][p]] for p in meta["training"])
            assert [actual[p] for p in meta["reserve"]]==supplied["reserve_bodies"]
            assert supplied["reserve_correct"]==sum(a==b for p in meta["reserve"] for a,b in zip(actual[p],f["tapes"][p]))
            assert supplied["map_exact"]==(gamma==[f["g"].index(p) for p in range(83)])
            root_result.update(map_exact=supplied["map_exact"],reserve_correct=supplied["reserve_correct"])
        values["root_only"] = root_result
        order = Counter()
        trigger_hits = Counter()
        for p in meta["training"]:
            for t,c in enumerate(f["rows"][p][1:]):
                order[c] += 1
                trigger_hits[c] += f["tapes"][p][t]==0
        choose = sorted((int(c) for c,d in meta["root"].items() if len(d)>1),
                        key=lambda c:(-trigger_hits[c],-(order[c]-trigger_hits[c]),c))
        records = []
        for r in partial_receipt["cases"][i]:
            slots = r["count"]
            prefix = HERE/f"partial_{i}_{slots}"
            log = prefix.with_suffix(".log")
            assert digest(log)==r["log_sha256"]
            note = dict(count=slots,status=r["status"],logs=model_log(log))
            if r["status"]!="PARENT_CAP":
                assert digest(prefix.with_suffix(".json"))==r["artifact_sha256"]
                assert r["clues"]==choose[:slots]
                assert r["pins"]==[meta["root"][str(c)][str(f["root"].index(c))] for c in r["clues"]]
                note["native_seconds"] = r["native_seconds"]
            if r["key"]:
                key_file = prefix.with_suffix(".key.json")
                model_file = prefix.with_suffix(".model")
                assert digest(key_file)==r["key_sha256"] and digest(model_file)==r["model_sha256"]
                assert json.loads(key_file.read_bytes())==r["key"]
                assignment = model_file.read_bytes()
                assert len(assignment)==meta["variables"]+1 and all(assignment[x] for x in r["pins"])
                clauses += audit_formula(i,meta,assignment)
                root,gamma = (r["key"][x] for x in ("root","gamma"))
                assert sorted(root)==sorted(gamma)==list(range(83))
                assert all(root[p]==c for c,p in selected(meta["root"],assignment).items())
                assert all(gamma[p]==c for p,c in selected(meta["gamma"],assignment).items())
                out = physical(f["rows"],root,gamma,meta["k"],meta["s"])
                assert all([h==0 for h in out[p]]==[h==0 for h in f["tapes"][p]] for p in meta["training"])
                assert r["reserve"]==[out[p] for p in meta["reserve"]]
                assert r["reserve_correct"]==sum(a==b for p in meta["reserve"] for a,b in zip(out[p],f["tapes"][p]))
                assert r["root_exact"]==(root==f["root"])
                assert r["map_exact"]==(gamma==[f["g"].index(p) for p in range(83)])
                note.update(root_exact=r["root_exact"],map_exact=r["map_exact"],reserve_correct=r["reserve_correct"])
            records.append(note)
        values["partial_root"] = records
        summary.append(values)
    audit = dict(status="PASS",code_sha256=digest(Path(__file__)),source_sha256=digest(path),root_source=digest(root_path),
                 partial_source=digest(partial_path),verified_full_clauses=clauses,models=summary,miniature=tiny())
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__ == "__main__":
    main()
