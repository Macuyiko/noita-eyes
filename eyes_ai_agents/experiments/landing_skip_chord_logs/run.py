import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path

import ortools
from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
SOURCE = HERE.parent/"suffix_ring_landing_skip/sources.json"
TIES = HERE.parent/"suffix_ring_all_inside/result.json"
MOD = 82


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def combine(a,b,k=1):
    c = dict(a[1])
    for i,v in b[1].items():
        c[i] = c.get(i,0)+k*v
    return (a[0]+k*b[0])%MOD,{i:v for i,v in c.items() if v}


def difference(form, target):
    c, coef = form
    lo = c + sum(min(0,v) for v in coef.values())
    hi = c + sum(max(0,v) for v in coef.values())
    return [v for v in range(lo,hi+1) if v%MOD==target]


def build(rows,ties):
    words = {(p,t):tuple(row[t-2:t+1]) for p,row in rows.items() for t in range(3,len(row))}
    assert len(words)==1009
    mids = defaultdict(set)
    for a,b,c in words.values():
        if a!=c:
            mids[a,c].add(b)
    candidates = sorted((a,next(iter(bs)),c) for (a,c),bs in mids.items() if len(bs)==1)
    ids = {w:i for i,w in enumerate(candidates)}
    model = cp_model.CpModel()
    variables = [model.new_bool_var(f"skip_{a}_{b}_{c}") for a,b,c in candidates]
    vertices = {tuple(sorted((a,c))) for a,c in mids}
    forms = {}
    adjacency = defaultdict(list)
    equations = []
    mixed = []
    expressions = []

    def restriction(form,residue,kind,where):
        possible = difference(form,residue)
        if kind=="forbid" and not possible:
            return False
        expressions.append(dict(form=form,residue=residue,kind=kind,where=where))
        expr = form[0]+cp_model.LinearExpr.weighted_sum(
            [variables[j] for j in form[1]],list(form[1].values()))
        if kind=="require":
            if not possible:
                model.add_bool_or([])
            else:
                model.add_linear_expression_in_domain(expr,cp_model.Domain.from_values(possible))
        else:
            for value in possible:
                model.add(expr!=value)
        return True

    def input_phase(w):
        a,b,c = w
        return (41 if a>c else 0, {ids[w]:-1} if w in ids else {})

    tied_ids = set()
    for index,e in enumerate(ties):
        left,right = [words[tuple(cell)] for cell in e["cells"]]
        a,_,c = left
        x,_,z = right
        if (a==c)!=(x==z):
            mixed.append(index)
            model.add_bool_or([])
        if a==c or x==z:
            continue
        tied_ids.update(ids[w] for w in (left,right) if w in ids)
        x,y = tuple(sorted((a,c))),tuple(sorted((x,z)))
        shift = combine(input_phase(left),input_phase(right),-1)
        edge = (x,y,shift,index)
        equations.append(edge)
        adjacency[x].append((y,shift,index))
        adjacency[y].append((x,combine((0,{}),shift,-1),index))
    components = defaultdict(list)
    tree = set()
    for x in sorted(vertices):
        if x in forms:
            continue
        forms[x] = (x,(0,{}))
        stack = [x]
        while stack:
            u = stack.pop()
            components[x].append(u)
            for v,shift,k in adjacency[u]:
                if v in forms:
                    continue
                forms[v] = (x,combine(forms[u][1],shift))
                tree.add(k)
                stack.append(v)
    cycles = 0
    for x,y,shift,k in equations:
        if k in tree:
            continue
        change = combine(combine(forms[y][1],forms[x][1],-1),shift,-1)
        restriction(change,0,"require",["cycle",k])
        cycles += 1

    simple_conflicts = 0
    for a,b,c in candidates:
        w = (a,b,c)
        if a<c and (c,a) in mids and len(mids[c,a])==1:
            d = next(iter(mids[c,a]))
            if d!=b:
                model.add_bool_or([~variables[ids[w]],~variables[ids[c,d,a]]])
                simple_conflicts += 1
    all_inputs = defaultdict(list)
    for w in sorted(set(words.values())):
        a,b,c = w
        if a!=c:
            x,phi = forms[tuple(sorted((a,c)))]
            all_inputs[x].append((w,combine(phi,input_phase(w))))
    doubling = 0
    for entries in all_inputs.values():
        for (w,form),(ori,base) in itertools.combinations(entries,2):
            f = combine(form,base,-1)
            for v in (1,81):
                doubling += restriction(f,v,"forbid",["doubling",w,ori])
    assert not model.validate()
    return model,variables,tied_ids,candidates,expressions,dict(
        chord_vertices=len(vertices),tree_edges=len(tree),cycles=cycles,
        max_component=max(map(len,components.values())),zero_mixed=mixed,
        local_double_skip_conflicts=simple_conflicts,doubling_constraints=doubling)


def solver(threads, seconds):
    out = cp_model.CpSolver()
    out.parameters.num_search_workers = threads
    out.parameters.max_time_in_seconds = seconds
    out.parameters.random_seed = 946
    return out


def scan(rows,ties,known):
    model,q,tied,candidates,forms,meta = build(rows,ties)
    if known:
        ranks = {x:i for i,x in enumerate(known["ring"])}
        book = set(known["codes"])
        bits = []
        for x,y,z in candidates:
            a,b,c = ranks[x],ranks[y],ranks[z]
            skip = (b-a)%83 in book and (b-a)%83==(c-b)%83
            assert int(skip)+int((c-a)%83 in book)==1
            bits.append(int(skip))
        clone = model.clone()
        for v,value in zip(q,bits,strict=True):
            clone.add(clone.get_bool_var_from_proto_index(v.index)==value)
        cp = solver(1,5)
        status = cp.solve(clone)
        assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
        meta["planted_tied_skips"] = sum(bits[i] for i in tied)
    opt = model.clone()
    opt.minimize(sum(opt.get_bool_var_from_proto_index(q[i].index) for i in sorted(tied)))
    cp = solver(16,10)
    status = cp.solve(opt)
    meta.update(status=cp.status_name(status),seconds=cp.wall_time,
                model_sha256=sha(str(model.proto).encode()))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        meta["min_witness"] = [i for i in sorted(tied) if cp.value(q[i])]
        meta["objective_bound"] = cp.best_objective_bound
    excluded,unknown = [],[]
    for i in sorted(tied):
        case = model.clone()
        case.add(case.get_bool_var_from_proto_index(q[i].index)==1)
        out = solver(1,.25)
        flag = out.solve(case)
        if flag==cp_model.INFEASIBLE:
            excluded.append(i)
        elif flag not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            unknown.append(i)
    meta.update(candidates=candidates,tied=sorted(tied),forms=forms,excluded=excluded,unknown=unknown)
    return meta


def main():
    dest = HERE/"result.json"
    assert not dest.exists() and ortools.__version__=="9.15.6755"
    assert pow(2,41,83)==82 and len({pow(2,j,83) for j in range(82)})==82
    src = read(SOURCE)
    rows = [r["rows"] for r in src]+[read(CORPUS)["full"]]
    ties = read(TIES)["retained"]
    results = []
    for i,case in enumerate(rows):
        assert sum(map(len,case.values()))==1036 and len(ties)==93
        result = scan(case,ties,src[i] if i<2 else None)
        results.append(result)
        print(i,{key:result.get(key) for key in ("cycles","max_component","status","min_witness","planted_tied_skips","doubling_constraints")},
              "tied flags",len(result["tied"]),"excluded",len(result["excluded"]),
              "unknown",len(result["unknown"]),flush=True)
    deps = [CORPUS,SOURCE,TIES,Path(__file__).resolve(),HERE/"PLAN.md"]
    out = dict(cases=results, hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in deps},
               key_hashes=[sha(bytes(r["ring"])) for r in src])
    dest.write_text(json.dumps(out,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
