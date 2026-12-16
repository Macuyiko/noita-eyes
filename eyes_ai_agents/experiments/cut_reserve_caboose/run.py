from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from random import Random
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT/"experiments/cut_reserve_boolean/run.py"
spec = spec_from_file_location("routes",BASE)
routes = module_from_spec(spec)
spec.loader.exec_module(routes)
N,K,SHIFT = 83,39,39
LIMIT = 20_000


def times(gap):
    return [[(0,d+2*(d>=gap)),(0,30+d+2*(d>=gap)),(1,d),(1,35+d)]
            for d in range(24)]


def model(row):
    formula,reset,classes = routes.model([row],K,SHIFT)
    _,domains,_,_ = routes.propagated([row],K,SHIFT)
    slots = {}
    cursor = 1
    for node,state in sorted(domains.items()):
        slots[node] = {}
        for eye,allowed in sorted(state.items()):
            slots[node][eye] = dict(zip(sorted(allowed),range(cursor,cursor+len(allowed))))
            cursor += len(allowed)
    assert reset==slots[()]
    alo = {tuple(c) for c in formula.clauses if all(x>0 for x in c)}
    assert all(tuple(domain.values()) in alo for state in slots.values() for domain in state.values())
    heads = [slots[tuple(row[:i])][eye] for i,eye in enumerate(row)]
    return formula,reset,classes,heads


def combine(rows,groups):
    formula = routes.CNF()
    layouts = []
    classes = None
    observed = []
    for row in rows:
        local,reset,bits,heads = model(row)
        offset = formula.nv
        formula.extend([[v+offset if v>0 else v-offset for v in c] for c in local.clauses])
        layouts.append({eye:{p:v+offset for p,v in choices.items()} for eye,choices in reset.items()})
        moved = [v+offset for v in bits]
        if classes is None:
            classes = moved
        else:
            for a,b in zip(classes,moved):
                formula.extend([[-a,b],[a,-b]])
        observed.append([{p:v+offset for p,v in choices.items()} for choices in heads])
    for group in groups:
        locations = [observed[p][i] for p,i in group]
        shared = set.intersection(*(set(heads) for heads in locations))
        common = {p:formula.nv+1+j for j,p in enumerate(sorted(shared))}
        formula.append(list(common.values()))
        if len(common)>1:
            formula.extend(routes.CardEnc.atmost(list(common.values()),bound=1,top_id=formula.nv,
                                                encoding=routes.EncType.seqcounter).clauses)
        for choices in locations:
            for head,var in choices.items():
                formula.append([-var,common[head]] if head in common else [-var])
    return formula,layouts,classes


def encode(heads,reset,classes):
    deck = reset.copy()
    out = []
    for head in heads:
        out.append(deck[head])
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if classes[head]:
            deck[K:] = deck[K:][::-1]
    return out


def decode(row,reset,classes):
    slots = [reset.index(x) for x in range(N)]
    heads = []
    for eye in row:
        head = slots[eye]
        if head>=K:
            break
        heads.append(head)
        cut = [(p+SHIFT)%N for p in slots]
        slots = [N+K-1-p if classes[head] and p>=K else p for p in cut]
    return heads


def solve(rows,groups):
    start = perf_counter()
    formula,layouts,classes = combine(rows,groups)
    with routes.Cadical195(bootstrap_with=formula.clauses) as solver:
        solver.conf_budget(LIMIT)
        answer = solver.solve_limited()
        out = dict(status="SAT" if answer is True else "UNSAT" if answer is False else "UNKNOWN",
            seconds=perf_counter()-start,conflicts=solver.accum_stats()["conflicts"],
            variables=formula.nv,clauses=len(formula.clauses))
        if answer is True:
            true = {v for v in solver.get_model() if v>0}
            bits = [int(v in true) for v in classes]
            resets = []
            decoded = []
            for row,layout in zip(rows,layouts):
                placed = {pos:eye for eye,choices in layout.items() for pos,v in choices.items() if v in true}
                spare = iter(sorted(set(range(N))-layout.keys()))
                reset = [placed[p] if p in placed else next(spare) for p in range(N)]
                heads = decode(row,reset,bits)
                assert encode(heads,reset,bits)==row
                resets.append(reset)
                decoded.append(heads)
            assert all(len({decoded[p][i] for p,i in group})==1 for group in groups)
            out.update(resets=resets,classes=bits,heads=decoded,
                       key_hash=sha256(bytes(resets[0]+resets[1]+bits)).hexdigest())
        return out


def plant(gap):
    rng = Random(564+gap)
    classes = [rng.randrange(2) for _ in range(K)]
    resets = [rng.sample(range(N),N) for _ in range(2)]
    word = rng.choices(range(K),k=24)
    copies = [word[:gap]+rng.choices(range(K),k=2)+word[gap:] for _ in range(2)]
    w1 = copies[0]+rng.choices(range(K),k=4)+copies[1]
    e2 = word+rng.choices(range(K),k=11)+word
    return [encode(row,reset,classes) for row,reset in zip((w1,e2),resets)],sha256(
        bytes(resets[0]+resets[1]+classes)).hexdigest()


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    starts = (40,45)
    body = [raw[n][start:] for n,start in zip(("W1","E2"),starts)]
    target = [body[0][:56],body[1][:59]]
    assert solve([[0,0],[2]], [[(0,0),(0,1)]])["status"]=="UNSAT"
    results = {}
    paths = (source,BASE,Path(routes.propagated.__code__.co_filename),HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    for gap in (11,12):
        groups = times(gap)
        rows,digest = plant(gap)
        original = solve(rows,groups)
        renamed = solve([[(17*x+5)%N for x in row] for row in rows],groups)
        assert original["status"]!="UNSAT" and renamed["status"]!="UNSAT"
        print("plant",gap,original["status"],renamed["status"],flush=True)
        case = None
        if original["status"]=="SAT":
            case = solve(target,groups)
            if "resets" in case:
                case["frozen_lengths"] = [len(decode(row,key,case["classes"]))
                                          for row,key in zip(body,case["resets"])]
            print("target",gap,case["status"],case["seconds"],flush=True)
        results[gap] = dict(original=original,renamed=renamed,plant_hash=digest,target=case)
        (HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                   indent=2)+"\n")
