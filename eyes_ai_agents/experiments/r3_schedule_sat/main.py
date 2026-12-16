"""Whole-panel segment constraints and fixed-map counterexamples."""

import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ONLINE = HERE.parent/"r3_online_transport"
LANDING = HERE.parent/"r3_trigger_landing"
TRANSPORT = HERE.parent/"r3_schedule_transport"
sys.path.insert(0,str(ONLINE))
from search import get_rules
from orbit import add_orbits,rules_for
from returns import join,unlikely
from main import CORPUS,bits,digest,propagate,read_frames
from learn import subset


def load_external(name,path):
    spec = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


segments = load_external("landing_segments",LANDING/"run.py")


def domain(model,x,mask,var=None):
    relation = model.add_linear_expression_in_domain(x,cp_model.Domain.from_values(list(bits(mask))))
    if var is not None:
        relation.only_enforce_if(var)


def make_master(rows,k,s,landing_mask,local,n=83):
    model = cp_model.CpModel()
    landing = model.new_int_var_from_domain(cp_model.Domain.from_values(list(bits(landing_mask))),"landing")
    key = [model.new_int_var(0,n-1,f"root_{c}") for c in range(n)]
    model.add_all_different(key)
    flags = []
    edge_count = 0
    for p,row in enumerate(rows):
        count = len(row)-1
        starts,ends,triggers = (defaultdict(list) for _ in range(3))
        projection = segments.census([[c] for c in row[1:]],k,s,witnesses=True,n=n)
        for a,b,kind,possible in projection["segments"]:
            viable = possible & landing_mask
            if not viable:
                continue
            arc = model.new_bool_var(f"seg_{p}_{a}_{b}_{kind}")
            starts[a].append(arc)
            ends[b].append(arc)
            if kind == "trigger":
                triggers[b].append(arc)
            if viable != landing_mask:
                domain(model,landing,viable,arc)
            edge_count += 1
            if a == 0:
                first = {}
                for pos in range(1,b+1):
                    h = (0,) if pos==b and kind=="trigger" else range(1,k)
                    card = row[pos]
                    mask = sum(1<<((p0+(pos-1)*s)%n) for p0 in h)
                    first[card] = first.get(card,(1<<n)-1)&mask
                for c,mask in first.items():
                    domain(model,key[c],mask,arc)
        model.add(sum(starts[0]) == 1)
        model.add(sum(ends[count]) == 1)
        for j in range(1,count):
            model.add(sum(ends[j]) == sum(starts[j]))
        z = [None]+[model.new_bool_var(f"tr_{p}_{j}") for j in range(1,count+1)]
        for j in range(1,count+1):
            model.add(z[j] == sum(triggers[j]))
        flags.append(z)
    for p in range(len(rows)):
        for q in range(p):
            shared = model.new_bool_var(f"shared_{p}_{q}_1")
            model.add(shared == 1)
            for j in range(1,min(len(rows[p]),len(rows[q]))):
                x,y = flags[p][j],flags[q][j]
                if rows[p][j] == rows[q][j]:
                    model.add(x == y).only_enforce_if(shared)
                else:
                    model.add_bool_or([x.negated(),y.negated(),shared.negated()])
                if j+1 < len(rows[p]) and rows[p][j+1] == rows[q][j]:
                    model.add_implication(shared,x)
                if j+1 < len(rows[q]) and rows[q][j+1] == rows[p][j]:
                    model.add_implication(shared,y)
                distinct = model.new_bool_var(f"diff_{p}_{q}_{j}")
                model.add_bool_xor([x,y,distinct.negated()])
                nxt = model.new_bool_var(f"shared_{p}_{q}_{j+1}")
                model.add_implication(nxt,shared)
                model.add_implication(nxt,distinct.negated())
                model.add_bool_or([nxt,shared.negated(),distinct])
                shared = nxt
    for entries in local.values():
        for banned,tests in entries:
            add_rule(model,flags,landing,landing_mask,banned,tests)
    model.minimize(sum(v for row in flags for v in row[1:]))
    return model,flags,landing,edge_count


def add_rule(model,flags,landing,enabled,banned,tests):
    banned &= enabled
    if not banned:
        return
    clause = []
    for panel,inspect,wanted in tests:
        for t in bits(inspect & ((1<<len(flags[panel]))-2)):
            v = flags[panel][t]
            clause.append(v.negated() if (wanted>>t)&1 else v)
    if banned != enabled:
        guard = model.new_bool_var(f"allowed_{len(model.proto.variables)}")
        domain(model,landing,enabled ^ banned,guard)
        clause.append(guard)
    model.add_bool_or(clause)


def projected(rows,route,k,s,d,n=83):
    return propagate(rows,route,n,k,s,1<<d)["status"] not in {"retained","cap"}


def shrink(rows,route,k,s,d):
    upper = max(map(len,rows))-1
    lower = 0
    while upper-lower > 1:
        mid = (upper+lower)//2
        if projected([v[:mid+1] for v in rows],[(t,p) for t,p in route if t<=mid],k,s,d):
            upper = mid
        else:
            lower = mid
    trial = [v[:upper+1] for v in rows]
    before = [(t,p) for t,p in route if t<=upper]
    live = list(range(len(rows)))
    for p in reversed(range(len(rows))):
        without = [j for j in live if j!=p]
        if without and projected(*subset(trial,before,without),k,s,d):
            live = without
    assert projected(*subset(trial,before,live),k,s,d)
    flags = [sum(1<<t for t,j in before if j>>p&1) for p in live]
    return dict(cut=upper,panels=live,flags=flags,landing=d)


def solve(model,tag,seconds):
    assert model.validate()==""
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.random_seed = 1175
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    path = HERE/f"{tag}.log"
    with path.open("w",encoding="utf-8") as sink:
        solver.log_callback = sink.write
        code = solver.solve(model)
    receipt = dict(status=solver.status_name(code),elapsed=solver.wall_time,branches=solver.num_branches,
                   conflicts=solver.num_conflicts,log_sha256=digest(path))
    return code,solver,receipt


def physical_model(rows,route,k,s,d,n=83):
    _,regions,links = read_frames(rows,route,n,k,s,1<<d)
    full = (1<<n)-1
    if any(0 in f.values() for f in regions):
        return None
    for i,(parent,_) in reversed(list(enumerate(links,1))):
        for c in regions[i]:
            regions[parent].setdefault(c,full)
    model = cp_model.CpModel()
    chart = [{c:model.new_int_var_from_domain(cp_model.Domain.from_values(list(bits(m))),f"f{i}_c{c}")
              for c,m in frame.items()} for i,frame in enumerate(regions)]
    for f in chart:
        model.add_all_different(f.values())
    gamma = [model.new_int_var(0,n-1,f"gamma{i}") for i in range(n)]
    model.add(gamma[0] == d)
    model.add_all_different(gamma)
    for i,(parent,offset) in enumerate(links,1):
        for c,to in chart[i].items():
            origin = chart[parent][c]
            if offset:
                crossed = model.new_bool_var(f"wrap{i}_{c}")
                start = model.new_int_var(0,n-1,f"from{i}_{c}")
                model.add(start == origin - offset + n*crossed)
            else:
                start = origin
            model.add_element(start,gamma,to)
    return model,chart[0],gamma


def exact(rows,route,k,s,d,tag):
    packed = physical_model(rows,route,k,s,d)
    if packed is None:
        return dict(status="INFEASIBLE",reason="local",key=None)
    model,first,gamma = packed
    status,solver,result = solve(model,tag,60)
    result["key"] = None
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        placed = {solver.value(v):c for c,v in first.items()}
        rest = iter(sorted(set(range(83)).difference(placed.values())))
        root = [placed[i] if i in placed else next(rest) for i in range(83)]
        result["key"] = dict(root=root,inverse=[solver.value(v) for v in gamma])
    return result


def trial(rows,k,s,mask,local,name):
    model,flags,landing,edges = make_master(rows,k,s,mask,local)
    iterations = []
    for i in range(8):
        tag = f"{name}_round{i}"
        code,solver,result = solve(model,tag,20)
        iterations.append(result)
        print(name,i,result["status"],round(result["elapsed"],3),result["branches"],flush=True)
        if code not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            break
        marks = defaultdict(int)
        for p,jumps in enumerate(flags):
            for t,v in enumerate(jumps[1:],1):
                if solver.value(v):
                    marks[t] |= 1<<p
        route = sorted(marks.items())
        d = solver.value(landing)
        result.update(route=route,landing=d,triggers=int(solver.objective_value),bound=solver.best_objective_bound)
        if not projected(rows,route,k,s,d):
            result["accepted_projection"] = True
            result["exact"] = exact(rows,route,k,s,d,f"{name}_exact")
            break
        rule = shrink(rows,route,k,s,d)
        result["rule"] = rule
        inspect = (1<<(rule["cut"]+1))-2
        tests = [(p,inspect,w) for p,w in zip(rule["panels"],rule["flags"],strict=True)]
        add_rule(model,flags,landing,mask,1<<d,tests)
        print(" rejected through raw",rule["cut"],"panels",rule["panels"],flush=True)
    return dict(edges=edges,iterations=iterations,gate=any(r.get("accepted_projection") for r in iterations))


def main():
    corpus = json.loads(CORPUS.read_bytes())
    rows = [corpus["full"][p] for p in corpus["names"]]
    assert sum(map(len,rows))==1036
    source = TRANSPORT/"result.json"
    plants = json.loads(source.read_bytes())["controls"][:2]
    artifacts = [ONLINE/"learned.json",ONLINE/"local.json"]
    archived,local = (json.loads(p.read_bytes()) for p in artifacts)
    f = {}
    for i,p in enumerate(plants):
        seq,k,s,d = p["rows"],p["k"],p["s"],p["g"].index(0)
        rules = get_rules(seq,k,s,False,archived["rules"],local["local"])
        full = join(add_orbits(rules,rules_for(seq),k),unlikely(83,k,s,seq),k)
        f[f"plant{i}"] = trial(seq,k,s,1<<d,full,f"plant{i}")
    gate = all(v["gate"] for v in f.values())
    if gate:
        for p in plants:
            k,s = p["k"],p["s"]
            rules = get_rules(rows,k,s,True,archived["rules"],local["local"])
            full = join(add_orbits(rules,rules_for(rows),k),unlikely(83,k,s,rows),k)
            f[f"eyes{k}"] = trial(rows,k,s,(1<<83)-(1<<k),full,f"eyes{k}")
    inputs = (CORPUS,source,Path(__file__),HERE/"PLAN.md",LANDING/"run.py",TRANSPORT/"main.py",
              ONLINE/"learn.py",ONLINE/"search.py",ONLINE/"orbit.py",ONLINE/"returns.py",*artifacts)
    payload = dict(cases=f,target_admitted=gate,hashes={str(p.relative_to(ROOT)):digest(p) for p in inputs})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
