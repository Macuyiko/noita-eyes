from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIES = ROOT/"experiments/finite_permutation_state/run.py"
sys.path.insert(0,str(TIES.parent))
from run import ties


def context(row,t,mode):
    if isinstance(mode,int):
        return t%mode
    if mode=="previous":
        return -1 if t==1 else row[t-1]
    return row[t]


def solve(rows,groups,mode):
    model = cp_model.CpModel()
    end = {(name,t):model.new_bool_var(f"front_{name}_{t}")
           for name,row in rows.items() for t in range(1,len(row))}
    context_bits = {}
    rank = {}
    for name,row in rows.items():
        latest = {}
        for t in range(1,len(row)):
            eye = row[t]
            if eye in latest:
                p = latest[eye]
                final = [end[name,j] for j in latest.values() if j>p]
                rank[name,t] = sum(final)+(82-len(final))*(1-end[name,p])
                model.add(rank[name,t]>=1)
                model.add(rank[name,t]<=81)
            latest[eye]=t
    for j,group in enumerate(groups):
        base = model.new_bool_var(f"base{j}")
        for name,t in group:
            key = context(rows[name],t,mode)
            if key not in context_bits:
                context_bits[key] = model.new_bool_var(f"context{key}")
            model.add_bool_xor([end[name,t],context_bits[key],base.Not()])
        ranks = [rank[cell] for cell in group if cell in rank]
        for r in ranks[1:]:
            model.add(r==ranks[0])
    if context_bits:
        model.add(next(iter(context_bits.values()))==0)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 2
    status = solver.solve(model)
    out = dict(status=solver.status_name(status),seconds=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        out["end"] = {name:[solver.value(end[name,t]) for t in range(1,len(row))]
                      for name,row in rows.items()}
        out["context"] = {k:solver.value(v) for k,v in context_bits.items()}
    return out


def planted(template,groups):
    rng = Random(539)
    heads = rng.sample(range(1,82),37)
    direction = {r:rng.randrange(2) for r in heads}
    clock = [0,1,0,1,1,0,1]
    fixed = {}
    for group in groups:
        fixed.update(dict.fromkeys(group,rng.choice(heads)))
    key = rng.sample(range(83),83)
    rows = {}
    for name,row in template.items():
        deck = key.copy()
        sample = [row[0]]
        for t in range(1,len(row)):
            r = fixed.get((name,t),rng.choice(heads))
            x = deck.pop(r)
            deck.insert(0 if direction[r]^clock[t%7] else len(deck),x)
            sample.append(x)
        rows[name] = sample
    return rows


def main():
    source = ROOT/"data/corpus.json"
    relations = ROOT/"experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows = json.loads(relations.read_bytes())["maximal"]
    group = ties(windows,11,False)
    sample = planted(rows,group)
    gate = solve(sample,group,7)
    assert "end" in gate,gate
    results = {}
    for gap,trim in product((11,12),(0,1)):
        groups = ties(windows,gap,trim)
        for mode in (*range(1,17),"previous","emitted"):
            out = solve(rows,groups,mode)
            results[f"{gap}_{trim}_{mode}"] = out
            print(gap,trim,mode,out["status"],flush=True)
    paths = (source,relations,TIES,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
        control=gate,control_rows=sample),indent=2)+"\n")


if __name__=="__main__":
    main()
