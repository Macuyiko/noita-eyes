import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GEOM = HERE.parent/"landing_skip_translation_states"
LOG = HERE.parent/"landing_skip_chord_logs"
SPARSE = HERE.parent/"landing_skip_sparse_modes"
CORPUS = ROOT/"data/corpus.json"
TIES = HERE.parent/"suffix_ring_all_inside/result.json"
SRC = HERE.parent/"suffix_ring_landing_skip/sources.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scan(rows,windows,loc,available,truth):
    idx = {tuple(w):i for i,w in enumerate(available)}
    literal = [tuple(tuple(rows[p][t-2:t+1]) for p,t in e["cells"]) for e in loc]
    flags = [[idx.get(w) for w in pair] for pair in literal]
    groups = defaultdict(list)
    for j,tie in enumerate(loc):
        groups[tie["policy"]].append(j)
    obligations = []
    for w in windows:
        g = w["policy"]
        a,b = w["cells"]
        paired = list(zip(rows[a[0]][a[1]:a[2]],rows[b[0]][b[1]:b[2]],strict=True))
        for i,j in itertools.combinations(range(len(paired)),2):
            if paired[i]!=paired[j] or (j-i)%2==0:
                continue
            chains = [[groups[g][t-2] for t in range(i+2,j,2)],
                      [groups[g][t-2] for t in range(i+3,j+1,2)]]
            assert all(chains)
            obligations.append(dict(window=g,offsets=[i,j],label_pair=paired[i],chains=chains))
    if truth:
        q = {x:i for i,x in enumerate(truth["ring"])}
        book = {0,*truth["codes"]}
        for w in windows:
            a,b = w["cells"]
            offsets = [(q[y]-q[x])%83 for x,y in zip(rows[a[0]][a[1]:a[2]],rows[b[0]][b[1]:b[2]],strict=True)]
            assert all(x!=y for x,y in itertools.pairwise(offsets))
        actual = []
        for w in available:
            a,b,c = map(q.__getitem__,w)
            actual.append((b-a)%83==(c-b)%83 and (b-a)%83 in book)
        for o in obligations:
            for chain in o["chains"]:
                assert any(sum(actual[i] for i in flags[j] if i is not None)==1 for j in chain)
    return flags,obligations


def tables(available,logs,audit):
    ids = {tuple(w):j for j,w in enumerate(available)}
    conv = {i:ids[tuple(logs["candidates"][i])] for i in logs["tied"]}
    return [(sorted(conv[i] for i in r["flags"]),[{conv[i] for i in b} for b in r["masks"]])
            for r in audit["tables"]]


def minimum(n,flags,obs,loc,table_data,translated):
    model = cp_model.CpModel()
    x = [model.new_bool_var(f"skip_{j}") for j in range(n)]
    different = []
    for j,(a,b) in enumerate(flags):
        left = x[a] if a is not None else 0
        right = x[b] if b is not None else 0
        flip = model.new_bool_var(f"relative_{j}")
        model.add_abs_equality(flip,left-right)
        different.append(flip)
        if loc[j]["policy"]==translated:
            model.add(flip==0)
        else:
            model.add(left+right<=1)
    for o in obs:
        if o["window"]!=translated:
            for path in o["chains"]:
                model.add_bool_or([different[j] for j in path])
    for scope,allowed in table_data:
        model.add_allowed_assignments([x[i] for i in scope],
                                      [tuple(int(i in on) for i in scope) for on in allowed])
    model.minimize(sum(x))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10
    solver.parameters.num_search_workers = 16
    solver.parameters.random_seed = 951
    status = solver.solve(model)
    result = dict(translated=translated,status=solver.status_name(status),wall=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result.update(skipped=[j for j,v in enumerate(x) if solver.value(v)],
                      lower_bound=solver.best_objective_bound)
    return result


def main():
    path = HERE/"drift.json"
    assert not path.exists()
    inputs = [[s["rows"] for s in read(SRC)],read(CORPUS)["full"]]
    rows = inputs[0]+[inputs[1]]
    location = read(TIES)["retained"]
    windows = [c["windows"] for c in read(GEOM/"result.json")["cases"]]
    options = read(SPARSE/"result.json")["cases"]
    logs = read(LOG/"result.json")["cases"]
    audit = read(LOG/"audit.json")["cases"]
    roots = read(SRC)
    reports = []
    for i,(data,w,o,l,a) in enumerate(zip(rows,windows,options,logs,audit,strict=True)):
        av = o["available"]
        flags,mandatory = scan(data,w,location,av,roots[i] if i<2 else None)
        permitted = (-1,) if i<2 else (-1,0,1,2)
        stable = tables(av,l,a)
        result = [minimum(len(av),flags,mandatory,location,stable,t) for t in permitted]
        print(i,len(mandatory),[(x["translated"],x["status"],x.get("lower_bound")) for x in result],flush=True)
        reports.append(dict(flags=flags,obligations=mandatory,cases=result,tables=[
            [s,[sorted(v) for v in choices]] for s,choices in stable]))
    deps = [CORPUS,TIES,SRC,GEOM/"result.json",GEOM/"audit.json",SPARSE/"result.json",LOG/"result.json",
            LOG/"audit.json",HERE/"DRIFT_PLAN.md",Path(__file__).resolve()]
    data = dict(cases=reports,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps})
    path.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
