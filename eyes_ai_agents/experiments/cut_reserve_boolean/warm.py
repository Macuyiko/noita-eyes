from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from sixty import HERE, ROOT, K, SHIFT, WIDTH, deep, read


def guide(rows,key):
    start = perf_counter()
    routes = deep.routes
    formula,reset_vars,classes = routes.model(rows,K,SHIFT)
    old = {eye:slot for slot,eye in enumerate(key[0])}
    signs = [var if old[eye]==slot else -var
             for eye,choices in reset_vars.items() for slot,var in choices.items()]
    signs.extend(var if bit else -var for var,bit in zip(classes,key[1]))
    with routes.Cadical195(bootstrap_with=formula.clauses) as solver:
        solver.set_phases(signs)
        solver.conf_budget(routes.LIMIT)
        status = solver.solve_limited()
        case = dict(status="SAT" if status is True else "UNSAT" if status is False else "UNKNOWN",
                    seconds=perf_counter()-start,conflicts=solver.accum_stats()["conflicts"],
                    phase_literals=len(signs),clauses=len(formula.clauses))
        if status is True:
            active = {x for x in solver.get_model() if x>0}
            placed = {slot:eye for eye,choices in reset_vars.items()
                      for slot,var in choices.items() if var in active}
            spare = iter(sorted(set(range(83))-reset_vars.keys()))
            key = [[placed[p] if p in placed else next(spare) for p in range(83)],
                   [int(v in active) for v in classes]]
            assert all(len(read(row,key))==len(row) for row in rows)
            case["key"] = key
            case["key_hash"] = sha256(bytes(key[0]+key[1])).hexdigest()
    return case


if __name__=="__main__":
    rows,digest = deep.plant(56060)
    prefix = deep.solve([r[:40] for r in rows],K,SHIFT)
    assert prefix["status"]!="UNSAT"
    print("Plant prefix",prefix["status"],prefix["seconds"],flush=True)
    plant = guide(rows,prefix["key"]) if "key" in prefix else None
    if plant:
        assert plant["status"]!="UNSAT"
        print("Guided plant",plant["status"],plant["seconds"],flush=True)
    source = ROOT/"data/corpus.json"
    previous = HERE/"deep_result.json"
    target = None
    if plant and "key" in plant:
        raw = json.loads(source.read_bytes())["full"]
        assert sum(map(len,raw.values()))==1036
        actual = {n:r[1:] for n,r in raw.items()}
        key = json.loads(previous.read_bytes())["result"]["key"]
        target = guide([r[:WIDTH] for r in actual.values()],key)
        if "key" in target:
            lengths = {n:len(read(r,target["key"])) for n,r in actual.items()}
            assert min(lengths.values())>=WIDTH
            assert lengths=={n:deep.arithmetic.replay(r,K,SHIFT,target["key"]) for n,r in actual.items()}
            edges = {tuple(actual[n][:i]) for n,length in lengths.items()
                     for i in range(WIDTH+1,length+1)}
            target["frozen"] = dict(lengths=lengths,distinct=len(edges),
                                    total=sum(lengths.values())-WIDTH*len(actual))
        print("Guided target",target["status"],target["seconds"],flush=True)
    paths = (source,previous,HERE/"WARM_PLAN.md",HERE/"sixty.py",HERE/"deep.py",
             HERE/"run.py",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"warm_result.json").write_text(json.dumps(dict(prefix=prefix,plant=plant,
        target=target,plant_key_hash=digest,hashes=hashes),indent=2)+"\n")
