"""Recheck segment witnesses, model logs and learned physical exclusions."""

import importlib.util
import json
import random
import re
from collections import defaultdict
from itertools import permutations,product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC = importlib.util.spec_from_file_location("r3_sat_master",HERE/"main.py")
engine = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(engine)
checker = engine.load_external("old_transport_check",engine.TRANSPORT/"audit.py")
cp_model = engine.cp_model


def per_panel(rows,route,n,k,s,d):
    flags = [set() for _ in rows]
    for t,panels in route:
        for p in range(len(rows)):
            if panels>>p&1:
                flags[p].add(t)
    starting = []
    for p,row in enumerate(rows):
        first = True
        offset = 0
        region = {}
        for t,c in enumerate(row[1:],1):
            f = t in flags[p]
            region[c] = region.get(c,set(range(n))) & {
                (head+offset)%n for head in ((0,) if f else range(1,k))}
            if f or t==len(row)-1:
                assert checker.match(region)
                if first:
                    starting.append(region)
                region = {c:{d}}
                first,offset = False,0
            else:
                offset += s
    pool = defaultdict(lambda:set(range(n)))
    for f in starting:
        for card,domain in f.items():
            pool[card].intersection_update(domain)
    assert checker.match(pool)
    for p,q in product(range(len(rows)),repeat=2):
        if p>=q:
            continue
        for t in range(1,min(len(rows[p]),len(rows[q]))):
            a,b = t in flags[p],t in flags[q]
            if rows[p][t]==rows[q][t]:
                assert a==b
            else:
                assert not (a and b)
            if t+1<len(rows[p]) and rows[p][t+1]==rows[q][t]:
                assert a
            if t+1<len(rows[q]) and rows[q][t+1]==rows[p][t]:
                assert b
            if a!=b:
                break
    return flags


def solver_log(result,tag):
    if "log_sha256" not in result:
        return None
    path = HERE/f"{tag}.log"
    assert engine.digest(path)==result["log_sha256"]
    text = path.read_text(encoding="utf-8")
    assert "num_search_workers: 16" in text and "status: "+result["status"] in text
    started = re.search(r"Starting search at\s+([\d.]+)s",text)
    return float(started[1]) if started else None


def validate_cuts(rows,rule,k,s):
    cut,d = rule["cut"],rule["landing"]
    selected = [rows[p][:cut+1] for p in rule["panels"]]
    masks = defaultdict(int)
    for p,flags in enumerate(rule["flags"]):
        for t in engine.bits(flags):
            masks[t] |= 1<<p
    ok,_ = checker.closed(selected,sorted(masks.items()),83,k,s,1<<d)
    assert ok


def encode(q,g,s,tapes):
    output = []
    for tape in tapes:
        deck = q
        cells = [0]
        for h in tape:
            cells.append(deck[h])
            deck = deck[s:]+deck[:s] if h else tuple(deck[i] for i in g)
        output.append(cells)
    return output


def tiny():
    rng = random.Random(117501)
    size,k = 5,2
    keys = list(permutations(range(size)))
    tested = physical = sats = 0
    for case in range(9):
        s,d = 2+case%2,2+case%3
        triggers = [g for g in keys if g.index(0)==d]
        plans = [(1,0,1,0,1),(1,1,0,1,0)]
        rows = encode(rng.choice(keys),rng.choice(triggers),s,plans)
        if case%3==1:
            rows[1][-1] = (rows[1][-1]+1)%size
        route = defaultdict(int)
        for p,tape in enumerate(plans):
            for t,h in enumerate(tape,1):
                if not h:
                    route[t] |= 1<<p
        ranked = sorted(route.items())
        expected = sum(checker.physical(rows,ranked,q,g,s,k) for q,g in product(keys,triggers))
        physical += len(keys)*len(triggers)
        master,jumps,_,_ = engine.make_master(rows,k,s,1<<d,{},n=size)
        for p,tape in enumerate(plans):
            for t,h in enumerate(tape,1):
                master.add(jumps[p][t]==int(h==0))
        planned = engine.physical_model(rows,ranked,k,s,d,n=size)
        for model in (master,planned[0] if planned else None):
            if model is None:
                continue
            cp = cp_model.CpSolver()
            cp.parameters.num_search_workers = 1
            code = cp.solve(model)
            feasible = code in (cp_model.OPTIMAL,cp_model.FEASIBLE)
            if model is not master:
                assert feasible == bool(expected)
            elif expected:
                assert feasible
            assert code in (cp_model.OPTIMAL,cp_model.FEASIBLE,cp_model.INFEASIBLE)
            sats += feasible
            tested += 1
    return dict(solver_checks=tested,physical_keys=physical,sat_models=sats)


def main():
    path = HERE/"result.json"
    receipt = json.loads(path.read_bytes())
    assert all(engine.digest(ROOT/p)==h for p,h in receipt["hashes"].items())
    corpus = json.loads(engine.CORPUS.read_bytes())
    real = [corpus["full"][p] for p in corpus["names"]]
    assert sum(map(len,real))==1036
    plants = json.loads((engine.TRANSPORT/"result.json").read_bytes())["controls"][:2]
    cases = {}
    for name,out in receipt["cases"].items():
        fixture = plants[int(name[-1])] if name.startswith("plant") else None
        rows = fixture["rows"] if fixture else real
        k,s = (fixture[x] for x in ("k","s")) if fixture else (int(name[4:]),29 if name=="eyes27" else 37)
        records = []
        if fixture:
            assert sum(map(len,rows))==1036
            d = fixture["g"].index(0)
            correct = defaultdict(int)
            for p,tape in enumerate(fixture["tapes"]):
                for t,h in enumerate(tape,1):
                    if h==0:
                        correct[t] |= 1<<p
            assert checker.physical(rows,sorted(correct.items()),tuple(fixture["root"]),fixture["g"],s,k)
        for i,r in enumerate(out["iterations"]):
            log_at = solver_log(r,f"{name}_round{i}")
            note = dict(status=r["status"],search_started=log_at,branches=r["branches"])
            if "route" in r:
                flags = per_panel(rows,r["route"],83,k,s,r["landing"])
                assert sum(map(len,flags))==r["triggers"]
                note["triggers"] = r["triggers"]
                if fixture:
                    assert r["landing"]==d
                    note["true_trigger_hits"] = sum(sum(1 for t in fs if fixture["tapes"][p][t-1]==0)
                                                   for p,fs in enumerate(flags))
                if "rule" in r:
                    validate_cuts(rows,r["rule"],k,s)
                    note["cut"] = r["rule"]["cut"]
                elif "exact" in r:
                    exact = r["exact"]
                    note["exact_search_started"] = solver_log(exact,f"{name}_exact")
                    if exact["key"] is not None:
                        root = exact["key"]["root"]
                        inv = exact["key"]["inverse"]
                        assert sorted(root)==sorted(inv)==list(range(83)) and inv[0]==r["landing"]
                        assert checker.physical(rows,r["route"],tuple(root),[inv.index(i) for i in range(83)],s,k)
            records.append(note)
        cases[name] = records
    assert receipt["target_admitted"] == all(receipt["cases"][f"plant{i}"]["gate"] for i in range(2))
    result = dict(status="PASS",code_sha256=engine.digest(Path(__file__)),source_sha256=engine.digest(path),
                  cases=cases,tiny=tiny())
    (HERE/"audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(result,flush=True)


if __name__ == "__main__":
    main()
