"""Check schedule guards and literal deck predictions independently."""

import json
import random
import re
from itertools import permutations
from pathlib import Path

import pycryptosat

from lazy import CORPUS,HERE,ROOT,SOURCE,Lazy,digest
from second import as_model,retrieve


def literal(rows,root,gamma,k,s):
    inv = [gamma.index(i) for i in range(len(gamma))]
    out = []
    for raw in rows:
        deck = root.copy()
        decoded = []
        for c in raw[1:]:
            index = deck.index(c)
            if index>=k:
                break
            decoded.append(index)
            deck = deck[s:]+deck[:s] if index else [deck[x] for x in inv]
        out.append(decoded)
    return out


def encode(tapes,root,gamma,s):
    inv = [gamma.index(x) for x in range(len(gamma))]
    out = []
    for heads in tapes:
        game = root.copy()
        seen = [0]
        for h in heads:
            seen.append(game[h])
            game = game[s:]+game[:s] if h else [game[p] for p in inv]
        out.append(seen)
    return out


def stable(rows,tapes):
    return all(len(c)==len(h)+1 for c,h in zip(rows,tapes,strict=True))


def tiny():
    rng = random.Random(117801)
    n,k = 5,2
    maps = list(permutations(range(n)))
    records = []
    checks = 0
    for i in range(8):
        d,s = 2+i%3,2+i%2
        root = list(rng.choice(maps))
        choices = [list(g) for g in maps if g[0]==d]
        tails = ((1,0,1,1,0,1,0),(1,1,0,1,0,1,1))
        rows = encode(tails,root,rng.choice(choices),s)
        if i%3==1:
            rows[1][5]=(rows[1][5]+1)%n
        if i%3==2:
            rows[0][1]=(rows[0][1]+1)%n
        expected = {tuple(g) for g in choices if stable(rows,literal(rows,root,g,k,s))}
        checks += len(choices)
        facts = Lazy(rows,root,k,s,d,with_static=False)
        if i%2:
            for p,start in enumerate(facts.first):
                if start is not None:
                    for t in range(start+1,len(rows[p])):
                        facts.learn(p,t,(start,))
        engine = pycryptosat.Solver(threads=1)
        added = 0
        found = set()
        for rounds in range(512):
            fresh = facts.cnf.data[added:]
            engine.add_clauses([list(x) for x in fresh])
            added += len(fresh)
            sat,assignment = engine.solve()
            if sat is False:
                break
            assert sat is True
            # An unconstrained last flag need not appear in the miniature CNF.
            padding = [False]*max(0,facts.cnf.vars+1-len(assignment))
            gamma,flags = facts.solution([*assignment,*padding])
            heads = literal(rows,root,gamma,k,s)
            if stable(rows,heads):
                assert tuple(gamma) not in found
                found.add(tuple(gamma))
                engine.add_clause([-facts.gamma[i].selector[x] for i,x in enumerate(gamma)])
                continue
            altered = False
            for p,(tape,out) in enumerate(zip(heads,flags,strict=True)):
                bad = next((t for t,(h,z) in enumerate(zip(tape,out),1) if (h==0)!=z),len(tape)+1)
                if bad < len(rows[p]):
                    history = tuple(t for t in range(1,bad) if out[t-1])
                    altered |= facts.learn(p,bad,history)
            assert altered
        else:
            raise AssertionError("tiny exhaustive test capped")
        assert found==expected
        records.append(dict(solutions=len(found),rounds=rounds+1,guards=len(facts.learned)))
    assert any(r["solutions"]>0 for r in records) and any(r["solutions"]==0 for r in records)
    return dict(map_pairs=checks,fixtures=records)


def second_columns(rows,decoded):
    trace = []
    for row,tape in zip(rows,decoded,strict=True):
        hits = [t for t,h in enumerate(tape,1) if h==0]
        if len(hits)>=2:
            trace.append(hits[1])
        elif len(tape)==len(row)-1:
            trace.append(None)
        else:
            return None
    return trace


def tiny_seconds():
    rng = random.Random(117802)
    n,k = 5,2
    options = list(permutations(range(n)))
    checks = 0
    for i in range(8):
        s,d = 2+i%2,2+i%3
        root = list(rng.choice(options))
        variants = [list(g) for g in options if g[0]==d]
        tapes = ((1,0,1,1,0,1),(1,1,0,1,0,1))
        rows = encode(tapes,root,rng.choice(variants),s)
        if i%3==1:
            rows[1][5] = (rows[1][5]+1)%n
        if i%3==2:
            rows[0][1] = (rows[0][1]+1)%n
        expected = [second_columns(rows,literal(rows,root,g,k,s)) for g in variants]
        active = [v for v in expected if v is not None]
        checks += len(variants)
        master,choices = as_model(rows,root,k,s,d)
        if choices is None:
            assert not active
            continue
        engine = pycryptosat.Solver(threads=1)
        engine.add_clauses([list(v) for v in master.cnf.data])
        for p,(_,positions) in enumerate(choices):
            kept = set()
            for t,var in positions:
                yes,vector = engine.solve(assumptions=[var])
                assert yes is not None
                if yes:
                    gam,seen = retrieve(master,choices,vector)
                    assert seen==second_columns(rows,literal(rows,root,gam,k,s))
                    kept.add(t)
            assert kept=={a[p] for a in active}
    return checks


def verify_seconds(case,fixture):
    rows,root,k,s = (fixture[x] for x in ("rows","root","k","s"))
    rows = rows[:7]
    d = fixture["g"].index(0)
    truth = second_columns(rows,fixture["tapes"][:7])
    assert truth is not None
    result = []
    maps = set()
    longest = 0
    for p,panel in enumerate(case["panels"]):
        first = next((t for t,h in enumerate(fixture["tapes"][p],1) if h==0),None)
        assert first==panel["first"]
        open_ = []
        unresolved = []
        for r in panel["possibilities"]:
            if r["status"]=="SAT":
                gamma = r["gamma"]
                assert sorted(gamma)==list(range(83)) and gamma[0]==d
                emitted = literal(rows,root,gamma,k,s)
                read = second_columns(rows,emitted)
                assert read==r["events"] and r["at"]==read[p]
                open_.append(r["at"])
                maps.add(tuple(gamma))
                longest = max(longest,sum(map(len,emitted)))
            elif r["status"]!="UNSAT":
                unresolved.append(r["at"])
        assert truth[p] in open_ or truth[p] in unresolved
        result.append(dict(supported=len(open_),unresolved=len(unresolved),true_second=truth[p],
                           true_confirmed=truth[p] in open_))
    generating = [fixture["g"].index(x) for x in range(83)]
    return dict(panels=result,witness_maps=len(maps),best_true_map_rows=max(
        (sum(a==b for a,b in zip(generating,gamma,strict=True)) for gamma in maps),default=0),
                best_physical_prefix_sum=longest)


def verify_run(record,fixture,base,precompute):
    rows,root,k,s = (fixture[p] for p in ("rows","root","k","s"))
    d = fixture["g"].index(0)
    source = rows[:7]
    gamma = [fixture["g"].index(i) for i in range(83)]
    generating = literal(rows,root,gamma,k,s)
    assert generating==fixture["tapes"]
    before = record["decoded_first_flags"]
    assert before==[next((t for t,h in enumerate(data,1) if h==0),None) for data in generating[:7]]
    clauses = base.with_suffix(".cnf")
    assert digest(clauses)==record["cnf_sha256"]
    with clauses.open("rb") as file:
        assert [int(x) for x in file.readline().split()[2:]]==[record["variables"],record["clauses"]]
    selected = set()
    if precompute:
        for p,first in enumerate(before):
            if first is not None:
                selected.update((p,t,(first,)) for t in range(first+1,len(source[p])))
        assert len(selected)==record["initial_reads"]
    counts = 0
    peak = 0
    flag_hits = []
    for r in record["rounds"]:
        if r["native_status"]!="SAT":
            continue
        candidate,flags = r["gamma"],r["flags"]
        assert sorted(candidate)==list(range(83)) and candidate[0]==d
        heads = literal(source,root,candidate,k,s)
        assert list(map(len,heads))==r["prefixes"]
        peak = max(peak,sum(r["prefixes"]))
        flags_seen = [tuple(t for t,z in enumerate(v,1) if z) for v in flags]
        if precompute:
            for p,first in enumerate(before):
                if first is None:
                    continue
                assert flags_seen[p][0]==first
                following = flags_seen[p][1] if len(flags_seen[p])>1 else len(source[p])-1
                assert len(heads[p])>=following
                assert [(x==0) for x in heads[p][:following]]==flags[p][:following]
        for p,t,past in selected:
            if tuple(x for x in flags_seen[p] if x<t)!=past:
                continue
            current = root.index(rows[p][t])
            for u in range(1,t):
                current = candidate[current] if flags[p][u-1] else (current-s)%83
            assert current<k and (current==0)==flags[p][t-1]
            counts += 1
        for p,t,history in r.get("learned",[]):
            item = p,t,tuple(history)
            assert item not in selected
            assert tuple(x for x in flags_seen[p] if x<t)==tuple(history)
            selected.add(item)
        hit = sum(t in flags_seen[p] for p,old in enumerate(generating[:7]) for t,h in enumerate(old,1) if h==0)
        flag_hits.append(hit)
    if record["result"]:
        end = record["result"]
        key = base.with_name(base.name+"_key.json")
        assert digest(key)==end["key_sha256"]
        recovered = json.loads(key.read_bytes())
        assert recovered==dict(root=root,gamma=end["gamma"])
        replay = literal(rows,root,end["gamma"],k,s)
        assert stable(source,replay[:7]) and replay[7:]==end["prediction"]
        assert end["reserve_correct"]==sum(a==b for p in (7,8) for a,b in zip(replay[p],generating[p]))
        assert end["exact"]==(end["gamma"]==gamma)
    # Validate the guard semantics under the actual full physical schedule.
    live = 0
    for p,t,history in selected:
        values = generating[p]
        if tuple(a for a in range(1,t) if values[a-1]==0)!=history:
            continue
        slot = root.index(rows[p][t])
        for a in range(1,t):
            slot = gamma[slot] if values[a-1]==0 else (slot-s)%83
        assert slot==values[t-1]
        live += 1
    return dict(peak=peak,sat_rounds=len(flag_hits),most_true_flag_hits=max(flag_hits,default=0),
                learned=len(selected),guarded_reads_checked=counts,true_guarded_reads=live)


def main():
    corpus = json.loads(CORPUS.read_bytes())
    assert sum(map(len,corpus["full"].values()))==1036
    plants = json.loads(SOURCE.read_bytes())["controls"][:2]
    documents = {key:HERE/f"{key}.json" for key in ("result","front_result")}
    out = {}
    for key,path in documents.items():
        data = json.loads(path.read_bytes())
        assert all(digest(ROOT/p)==h for p,h in data["hashes"].items())
        summaries = []
        prefix = "front" if key=="front_result" else "plant"
        for p,(receipt,fixture) in enumerate(zip(data["cases"],plants,strict=True)):
            where = HERE/f"{prefix}{p}"
            log = where.with_suffix(".log")
            assert digest(log)==receipt["log_sha256"]
            state = dict(status=receipt["status"],native_calls=len(re.findall(r"\[solve\].*ret:",log.read_text(encoding="utf-8"))))
            if receipt["status"]!="PARENT_CAP":
                file = where.with_suffix(".json")
                assert digest(file)==receipt["artifact_sha256"]
                raw = json.loads(file.read_bytes())
                state.update(verify_run(raw,fixture,where,prefix=="front"),elapsed=raw["elapsed"],
                             clauses=raw["clauses"],initial_clauses=raw["initial_clauses"])
            summaries.append(state)
        out[key]=summaries
    second_file = HERE/"second.json"
    second = json.loads(second_file.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in second["hashes"].items())
    counts = [verify_seconds(t,f) for t,f in zip(second["cases"],plants,strict=True)]
    documents["second"] = second_file
    audit = dict(status="PASS",code_sha256=digest(Path(__file__)),summary=out,tiny=tiny(),tiny_seconds=tiny_seconds(),
                 seconds_projection=counts,inputs={k:digest(v) for k,v in documents.items()})
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__=="__main__":
    main()
