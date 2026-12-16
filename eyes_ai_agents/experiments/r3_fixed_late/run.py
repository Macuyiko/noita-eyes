"""Find one exact trigger map for each frozen late R3 prefix."""

import hashlib
import json
import random
import sys
from pathlib import Path
from time import monotonic

import ortools
from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PREVIOUS = HERE.parent / "r3_trigger_reuse/third.json"
SEED = 1169


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(rows, n, k, s, schedule):
    t,c,u,a,b,end = schedule[:6]
    domains = {}
    arcs = {}
    third = set()
    full = set(range(n))
    for row in rows:
        active = ()
        for raw in range(1,min(end+1,len(row))):
            label = row[raw]
            flag = raw == t and label == c or raw == u and label == (b if active else a)
            elapsed = raw - (active[-1]+1 if active else 1)
            offset = s*elapsed % n
            heads = range(k) if raw == end else (0,) if flag else range(1,k)
            key = active,label
            domains[key] = domains.get(key,full) & {(offset+h) % n for h in heads}
            if raw == end:
                third.add((key,offset))
            if flag:
                after = (*active,raw)
                arcs[after] = active,offset
                active = after
    for active,label in list(domains):
        while active:
            active = active[:-1]
            domains.setdefault((active,label),full.copy())
    return domains,arcs,third


def make_model(rows,n,k,s,schedule):
    domains,arcs,third = stage(rows,n,k,s,schedule)
    if any(not vals for vals in domains.values()):
        return None
    model = cp_model.CpModel()
    landing = schedule[6]
    gamma = [model.new_int_var_from_domain(cp_model.Domain.from_values(landing),"landing")]
    gamma += [model.new_int_var(0,n-1,f"gamma_{i}") for i in range(1,n)]
    model.add_all_different(gamma)
    lookup = {}
    by_frame = {}
    for key,places in sorted(domains.items()):
        active,label = key
        x = model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(places)),
                                          f"pos_{active}_{label}")
        lookup[key] = x
        by_frame.setdefault(active,[]).append(x)
    for items in by_frame.values():
        model.add_all_different(items)
    for (history,label),x in lookup.items():
        if not history:
            continue
        parent,offset = arcs[history]
        place = lookup[parent,label]
        region = domains[parent,label]
        if offset == 0:
            idx = place
        elif len(region) == 1:
            idx = (next(iter(region))-offset) % n
        else:
            choices = [(p,(p-offset) % n) for p in sorted(region)]
            idx = model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(z for _,z in choices)),
                                                f"read_{history}_{label}")
            model.add_allowed_assignments([place,idx],choices)
        model.add_element(idx,gamma,x)
    flags = []
    for key,offset in sorted(third):
        if offset not in domains[key]:
            continue
        flag = model.new_bool_var(f"third_{key}")
        model.add(lookup[key] == offset).only_enforce_if(flag)
        flags.append(flag)
    model.add_bool_or(flags)
    return model,lookup,gamma


def decrypt(rows,root,inverse,s,k):
    out = []
    g = [inverse.index(i) for i in range(len(inverse))]
    for row in rows:
        deck = root.copy()
        decoded = []
        for label in row[1:]:
            head = deck.index(label)
            if head >= k:
                break
            decoded.append(head)
            deck = deck[s:] + deck[:s] if head else [deck[i] for i in g]
        out.append(decoded)
    return out


def timed(rows,n,k,s,schedule,tag,seconds,workers):
    start = monotonic()
    built = make_model(rows,n,k,s,schedule)
    if built is None:
        return dict(status="INFEASIBLE",reason="empty local domain",key=None)
    model,lookup,gamma = built
    assert model.validate() == ""
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.random_seed = SEED
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = HERE/f"{tag}.log"
    with log.open("w",encoding="utf-8") as stream:
        solver.log_callback = stream.write
        status = solver.solve(model)
    key = None
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        root = [-1]*n
        for (history,label),var in lookup.items():
            if not history:
                root[solver.value(var)] = label
        unused = iter(sorted(set(range(n))-set(root)))
        root = [next(unused) if c < 0 else c for c in root]
        inv = [solver.value(v) for v in gamma]
        key = dict(root=root,gamma=inv)
    result = dict(status=solver.status_name(status),key=key,wall=solver.wall_time,
                  total=monotonic()-start,branches=solver.num_branches,conflicts=solver.num_conflicts,
                  stats=model.model_stats(),log_sha256=digest(log))
    print(tag,result["status"],round(result["wall"],3),result["branches"],flush=True)
    return result


def descriptor(rows,tapes,end):
    events = [i for i in range(1,end+1) if any(t[i-1] == 0 for t in tapes if len(t) >= i)]
    assert len(events) == 3 and events[-1] == end
    t,u,_ = events
    first = {p for p,tape in enumerate(tapes) if len(tape) >= t and tape[t-1] == 0}
    [c] = {rows[p][t] for p in first}
    cohorts = [{row[u] for p,row in enumerate(rows) if len(row) > u and tapes[p][u-1] == 0
                and (p in first) == changed} for changed in (False,True)]
    assert all(len(x) <= 1 for x in cohorts)
    return [t,c,u,*[next(iter(x),None) for x in cohorts],end]


def plant(lengths,n,k,s,template,source,seed):
    rng = random.Random(seed)
    t,c,u,a,b,end,landing = template
    root = rng.sample(range(n),n)
    gamma = [-1] * n
    gamma[0] = rng.choice(landing)
    gamma[1:] = rng.sample(sorted(set(range(n))-{gamma[0]}),n-1)
    g = [gamma.index(i) for i in range(n)]
    rows,tapes = [],[]
    for p,length in enumerate(lengths):
        first = source[p][t] == c
        again = source[p][u] == (b if first else a)
        tape = [rng.randrange(1,k) if i <= end else rng.randrange(k) for i in range(1,length)]
        for i,flag in ((t,first),(u,again),(end,p==0)):
            if flag:
                tape[i-1] = 0
        tapes.append(tape)
        deck = root.copy()
        out = [rng.randrange(n)]
        for h in tape:
            out.append(deck[h])
            deck = deck[s:] + deck[:s] if h else [deck[i] for i in g]
        rows.append(out)
    schedule = descriptor(rows,tapes,end)+[landing]
    return dict(n=n,k=k,s=s,rows=rows,schedule=schedule,seed=seed,
                real_root=root,real_gamma=gamma,real_tapes=tapes)


def solve_case(case,tag,seconds,workers):
    n,k,s,rows,desc = (case[x] for x in ("n","k","s","rows","schedule"))
    outcome = timed(rows,n,k,s,desc,tag,seconds,workers)
    key = outcome["key"]
    if key:
        full = decrypt(rows,key["root"],key["gamma"],s,k)
        assert descriptor(rows,full,desc[5]) == desc[:6]
        assert all(len(t) >= min(desc[5],len(r)-1) for r,t in zip(rows,full,strict=True))
        outcome["freeze_sha256"] = hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()
        outcome["decoded"] = full
    return outcome


def main():
    raw = json.loads(CORPUS.read_bytes())
    earlier = json.loads(PREVIOUS.read_bytes())
    rows = [raw["full"][p] for p in raw["names"]]
    assert sum(map(len,rows)) == 1036
    wanted = []
    for k,group in earlier["target"].items():
        maximum = max(j for records in group.values() for r in records for j,_ in r[-1])
        [(s,r,j,mask)] = [(int(s),r,j,mask) for s,records in group.items() for r in records
                           for j,mask in r[-1] if j == maximum]
        schedule = r[:5]+[j,[d for d in range(83) if mask >> d & 1]]
        wanted.append(dict(n=83,k=int(k),s=s,rows=rows,schedule=schedule))
    case_outputs = {}
    for index, case in enumerate(wanted):
        tag = f"plant{case['k']}"
        fixture = plant(list(map(len,rows)),case["n"],case["k"],case["s"],case["schedule"],rows,116900+index)
        result = solve_case(fixture,tag,45,16)
        case_outputs[tag] = dict(case=fixture,result=result)
    admitted = all(item["result"]["key"] is not None for item in case_outputs.values())
    if admitted:
        for case in wanted:
            tag = f"eyes{case['k']}"
            case_outputs[tag] = dict(case=case,result=solve_case(case,tag,45,16))
    source = (CORPUS,PREVIOUS,Path(__file__),HERE/"PLAN.md")
    rec = dict(version=ortools.__version__,python=sys.version,cases=case_outputs,gate=admitted,
               hashes={str(p.relative_to(ROOT)):digest(p) for p in source})
    (HERE/"result.json").write_text(json.dumps(rec,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
