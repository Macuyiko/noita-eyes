from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195, Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPLITS = ROOT/"experiments/cut_reserve_splits"
sys.path.insert(0,str(SPLITS))
from pruned import propagated
from run import arithmetic, continuation, generate

N = 83
LIMIT = 30_000


def model(rows,k,shift):
    tree,domains,cut,flip = propagated(rows,k,shift)
    pool = IDPool()
    formula = CNF()
    slots = {prefix:{card:{p:pool.id() for p in sorted(choices)}
                      for card,choices in sorted(state.items())}
             for prefix,state in sorted(domains.items())}

    def at_most_one(lits):
        if len(lits)>1:
            formula.extend(CardEnc.atmost(lits,vpool=pool,encoding=EncType.seqcounter).clauses)

    for state in slots.values():
        for choices in state.values():
            lits = list(choices.values())
            formula.append(lits)
            at_most_one(lits)
        by_position = [[] for _ in range(N)]
        for choices in state.values():
            for p,var in choices.items():
                by_position[p].append(var)
        for lits in by_position:
            at_most_one(lits)
    classes = [pool.id() for _ in range(k)]
    inverse = [dict(zip(move,range(N))) for move in (cut,flip)]
    for prefix,children in sorted(tree.items()):
        for child in children:
            bit = pool.id()
            before = slots[prefix]
            for head,var in before[child[-1]].items():
                formula.append([-var,-bit,classes[head]])
                formula.append([-var,bit,-classes[head]])
            for card,after in slots[child].items():
                for selector,move,back in zip((bit,-bit),(cut,flip),inverse):
                    for p,var in before[card].items():
                        next_var = after.get(move[p])
                        formula.append([selector,-var]+([next_var] if next_var else []))
                    for p,var in after.items():
                        prev_var = before[card].get(back[p])
                        formula.append([selector,-var]+([prev_var] if prev_var else []))
    return formula,slots[()],classes


def solve(rows,k,shift,engine=Cadical195):
    started = perf_counter()
    formula,reset_vars,classes = model(rows,k,shift)
    with engine(bootstrap_with=formula.clauses) as solver:
        solver.conf_budget(LIMIT)
        outcome = solver.solve_limited()
        stats = solver.accum_stats()
        result = dict(status="SAT" if outcome is True else "UNSAT" if outcome is False else "UNKNOWN",
                      seconds=perf_counter()-started,variables=formula.nv,clauses=len(formula.clauses),
                      conflicts=stats.get("conflicts"))
        if outcome is True:
            true = set(v for v in solver.get_model() if v>0)
            placed = {slot:card for card,choices in reset_vars.items()
                      for slot,var in choices.items() if var in true}
            spare = iter(sorted(set(range(N))-reset_vars.keys()))
            key = [[placed[p] if p in placed else next(spare) for p in range(N)],
                   [int(c in true) for c in classes]]
            assert all(arithmetic.replay(row,k,shift,key)==len(row) for row in rows)
            result["key"] = key
            result["key_hash"] = sha256(bytes(key[0]+key[1])).hexdigest()
    return result


if __name__=="__main__":
    controls = {}
    for k,s in ((8,26),(39,39)):
        plant,digest = generate(k,s)
        original = solve(plant,k,s)
        renamed = solve([[(17*x+5)%N for x in row] for row in plant],k,s)
        assert original["status"]!="UNSAT" and renamed["status"]!="UNSAT"
        controls[k] = dict(original=original,renamed=renamed,plant_hash=digest)
        print("Plant",k,original["status"],renamed["status"],flush=True)
    negative = solve([[0,0]],8,26)
    assert negative["status"]=="UNSAT"
    corpus = ROOT/"data/corpus.json"
    prior = SPLITS/"result.json"
    rows = {n:r[1:] for n,r in json.loads(corpus.read_bytes())["full"].items()}
    assert sum(map(len,rows.values()))==1027
    fit = [row[:26] for row in rows.values()]
    cases = {}
    checks = {}
    paths = (corpus,prior,SPLITS/"run.py",SPLITS/"pruned.py",HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    for params,old in json.loads(prior.read_bytes())["results"].items():
        k,s = map(int,params.split(","))
        eligible = 11<=k<=14 and controls[8]["original"]["status"]=="SAT"
        eligible |= (k,s)==(39,39) and controls[39]["original"]["status"]=="SAT"
        if not eligible or old["status"]!="UNKNOWN":
            continue
        case = solve(fit,k,s)
        cases[params] = case
        if "key" in case:
            case["frozen"] = continuation(rows,k,s,case["key"])
        print(params,case["status"],round(case["seconds"],2),case["conflicts"],flush=True)
    for params,case in cases.items():
        if case["status"]=="UNSAT":
            k,s = map(int,params.split(","))
            checks[params] = solve(fit,k,s,Glucose4)
            assert checks[params]["status"] in ("UNSAT","UNKNOWN")
    counts = Counter(c["status"] for c in cases.values())
    print("Target totals:",dict(counts),flush=True)
    (HERE/"result.json").write_text(json.dumps(dict(controls=controls,negative=negative,cases=cases,
        checks=checks,counts=counts,hashes=hashes),indent=2)+"\n")
