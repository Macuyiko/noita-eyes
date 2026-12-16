from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from random import Random
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROUTES = ROOT/"experiments/cut_reserve_boolean/run.py"
spec = spec_from_file_location("cut_reserve_routes",ROUTES)
routes = module_from_spec(spec)
spec.loader.exec_module(routes)
K = SHIFT = 39
WIDTH = 40
LIMIT = 16_000


def heads(row,key):
    reset,classes = key
    position = [reset.index(eye) for eye in range(83)]
    out = []
    for eye in row:
        head = position[eye]
        if head>=K:
            break
        out.append(head)
        position = [(slot+SHIFT)%83 for slot in position]
        if classes[head]:
            position = [82+K-slot if slot>=K else slot for slot in position]
    return out


def add_cap(rows,maximum):
    formula,reset,classes = routes.model(rows,K,SHIFT)
    tree,domains,_,_ = routes.propagated(rows,K,SHIFT)
    # The route builder allocates all position variables before any
    # counters. Independently reconstruct and validate that numbering.
    next_var = 1
    slots = {}
    for node,state in sorted(domains.items()):
        slots[node] = {}
        for eye,allowed in sorted(state.items()):
            positions = sorted(allowed)
            slots[node][eye] = dict(zip(positions,range(next_var,next_var+len(positions))))
            next_var += len(positions)
    assert reset==slots[()]
    positive = {tuple(clause) for clause in formula.clauses if all(x>0 for x in clause)}
    assert all(tuple(choices.values()) in positive for state in slots.values()
               for choices in state.values())
    usage = [formula.nv+1+h for h in range(K)]
    observed = set()
    for node,children in tree.items():
        for child in children:
            for head,var in slots[node][child[-1]].items():
                observed.add((-var,usage[head]))
    formula.extend(sorted(observed))
    formula.extend(routes.CardEnc.atmost(usage,bound=maximum,top_id=formula.nv,
                                        encoding=routes.EncType.seqcounter).clauses)
    return formula,reset,classes,len(observed)


def solve(rows,maximum):
    start = perf_counter()
    formula,reset_vars,classes,links = add_cap(rows,maximum)
    with routes.Cadical195(bootstrap_with=formula.clauses) as solver:
        solver.conf_budget(LIMIT)
        verdict = solver.solve_limited()
        case = dict(status="SAT" if verdict is True else "UNSAT" if verdict is False else "UNKNOWN",
                    seconds=perf_counter()-start,variables=formula.nv,clauses=len(formula.clauses),
                    conflicts=solver.accum_stats()["conflicts"],links=links)
        if verdict is True:
            true = {x for x in solver.get_model() if x>0}
            placed = {slot:eye for eye,choices in reset_vars.items()
                      for slot,var in choices.items() if var in true}
            spare = iter(sorted(set(range(83))-reset_vars.keys()))
            key = [[placed[p] if p in placed else next(spare) for p in range(83)],
                   [int(v in true) for v in classes]]
            decoded = [heads(row,key) for row in rows]
            assert all(len(h)==len(row) and routes.arithmetic.replay(row,K,SHIFT,key)==len(row)
                       for h,row in zip(decoded,rows))
            support = len({h for row in decoded for h in row})
            assert support<=maximum
            case.update(key=key,support=support,key_hash=sha256(bytes(key[0]+key[1])).hexdigest())
        return case


def plant():
    rng = Random(563)
    reset = rng.sample(range(83),83)
    classes = [rng.randrange(2) for _ in range(K)]
    alphabet = rng.sample(range(K),27)
    common = rng.choices(alphabet,k=5)
    rows = []
    for size,stem in ((3,24),(2,6),(1,9),(3,20)):
        prefix = common+rng.choices(alphabet,k=stem-5)
        for _ in range(size):
            deck = reset.copy()
            row = []
            for head in prefix+rng.choices(alphabet,k=WIDTH-stem):
                row.append(deck[head])
                deck = deck[-SHIFT:]+deck[:-SHIFT]
                if classes[head]:
                    deck[K:] = deck[K:][::-1]
            rows.append(row)
    return rows,sha256(bytes(reset+classes+alphabet)).hexdigest()


if __name__=="__main__":
    rows,digest = plant()
    controls = {}
    for name,fixture,cap in (("plant",rows,30),
                             ("renamed",[[(17*x+5)%83 for x in r] for r in rows],30),
                             ("sibling_negative",[[0],[1]],1)):
        case = solve(fixture,cap)
        controls[name] = case
        print(name,case["status"],case["seconds"],case["conflicts"],flush=True)
    assert controls["sibling_negative"]["status"]=="UNSAT"
    assert controls["plant"]["status"]!="UNSAT" and controls["renamed"]["status"]!="UNSAT"
    source = ROOT/"data/corpus.json"
    target = None
    if controls["plant"]["status"]=="SAT":
        raw = json.loads(source.read_bytes())["full"]
        assert sum(map(len,raw.values()))==1036
        body = {n:r[1:] for n,r in raw.items()}
        target = solve([r[:WIDTH] for r in body.values()],30)
        if "key" in target:
            key = target["key"]
            decoded = {n:heads(row,key) for n,row in body.items()}
            lengths = {n:len(row) for n,row in decoded.items()}
            assert all(lengths[n]==routes.arithmetic.replay(row,K,SHIFT,key) for n,row in body.items())
            distinct = {tuple(body[n][:i]) for n,length in lengths.items()
                        for i in range(WIDTH+1,length+1)}
            target["frozen"] = dict(decoded=decoded,lengths=lengths,distinct=len(distinct),
                                    total=sum(lengths.values())-9*WIDTH)
        print("target",target["status"],target["seconds"],target["conflicts"],flush=True)
    paths = (source,ROUTES,Path(routes.propagated.__code__.co_filename),
             HERE/"CAP_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"support_result.json").write_text(json.dumps(dict(controls=controls,target=target,
        plant_hash=digest,hashes=hashes),indent=2)+"\n")
