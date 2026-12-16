from hashlib import sha256
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K = 83,39
START = (15,20)
DOMAIN = set(range(N))
LIVE = set(range(K))
CUT = [(p+K)%N for p in range(N)]
FLIP = [121-p if p>=K else p for p in CUT]


def slot_paths(row,bits,start):
    deck = list(range(N))
    domain = {eye:DOMAIN.copy() for eye in row}
    live = []
    for t,eye in enumerate(row[start:]):
        allowed = deck[:K]
        live.append(allowed)
        domain[eye].intersection_update(allowed)
        deck = deck[-K:]+deck[:-K]
        if bits>>t&1:
            deck[K:] = deck[K:][::-1]
    return domain,live


def build_domains(row,bits,start):
    terminal,frames = slot_paths(row,bits,start)
    domains = [{} for _ in range(start)]+[terminal]
    for t in range(start-1,-1,-1):
        domains[t] = {eye:{p for p in DOMAIN if CUT[p] in allowed or FLIP[p] in allowed}
                      for eye,allowed in domains[t+1].items()}
        domains[t][row[t]].intersection_update(LIVE)
    return domains,frames


def solve(rows,seed,known=None,cap=None,offsets=range(7)):
    layouts = [build_domains(row,bits,start) for row,bits,start in zip(rows,seed,START)]
    common = {}
    for domain,_ in layouts:
        for eye,allowed in domain[0].items():
            common[eye] = common.get(eye,DOMAIN)&allowed
    if any(not options for options in common.values()):
        return dict(status="INFEASIBLE",seconds=0)
    model = cp_model.CpModel()

    def variable(options,label):
        return model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(options)),label)

    initial = {eye:variable(opts,f"initial{eye}") for eye,opts in common.items()}
    shared = {d:model.new_int_var(0,K-1,f"shared{d}") for d in offsets}
    moves = []
    for panel,((domains,frames),row,start) in enumerate(zip(layouts,rows,START)):
        history = [model.new_bool_var(f"flip{panel}_{t}") for t in range(start)]
        moves.append(history)
        if known is not None:
            for t,bit in enumerate(history):
                model.add(bit==(known[panel]>>t)&1)
        if cap is not None:
            model.add(sum(history)<=cap)
        pos = {eye:initial[eye] for eye in domains[0]}
        options = {eye:common[eye] for eye in pos}
        for t,bit in enumerate(history):
            following = {}
            for eye,before in pos.items():
                possible = {CUT[p] for p in options[eye]}|{FLIP[p] for p in options[eye]}
                allowed = possible&domains[t+1][eye]
                if not allowed:
                    return dict(status="INFEASIBLE",seconds=0)
                after = variable(allowed,"position")
                if len(options[eye])<=12:
                    model.add_allowed_assignments((before,bit,after),
                        [(p,b,move[p]) for p in sorted(options[eye])
                         for b,move in enumerate((CUT,FLIP)) if move[p] in allowed])
                else:
                    cut = model.new_int_var(0,N-1,"cut")
                    wrap = model.new_bool_var("wrap")
                    reserve = model.new_bool_var("reserve")
                    model.add(cut==before+K-N*wrap)
                    model.add(cut>=K).only_enforce_if(reserve)
                    model.add(cut<K).only_enforce_if(~reserve)
                    model.add(after+cut==121).only_enforce_if(bit,reserve)
                    model.add(after==cut).only_enforce_if(~bit)
                    model.add(after==cut).only_enforce_if(~reserve)
                following[eye] = after
                options[eye] = allowed
            pos = following
        for d,h in shared.items():
            for i in (d,d+(30 if panel==0 else 35)):
                eye = row[start+i]
                model.add_allowed_assignments((pos[eye],h),
                    [(slot,j) for j,slot in enumerate(frames[i]) if slot in options[eye]])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.random_seed = 572
    verdict = solver.solve(model)
    out = dict(status=solver.status_name(verdict),seconds=solver.wall_time,branches=solver.num_branches)
    if verdict in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        starts = {eye:solver.value(p) for eye,p in initial.items()}
        words = [sum(solver.value(b)<<t for t,b in enumerate(row)) for row in moves]
        common_heads = {d:solver.value(h) for d,h in shared.items()}
        check(rows,seed,starts,words,common_heads)
        out.update(initial=starts,bridge=words,heads=common_heads)
    return out


def check(rows,seed,starts,words,common_heads):
    for p,(row,bits,start,word) in enumerate(zip(rows,seed,START,words)):
        deck = list(range(N))
        for t,eye in enumerate(row):
            head = deck.index(starts[eye])
            assert head<K
            if t>=start:
                d = t-start
                offset = d-(30 if p==0 else 35)
                for i in (d,offset):
                    if i in common_heads:
                        assert head==common_heads[i]
            deck = deck[-K:]+deck[:-K]
            flip = (word>>t)&1 if t<start else (bits>>(t-start))&1
            if flip:
                deck[K:] = deck[K:][::-1]


def fixture():
    rng = Random(572)
    reset = rng.sample(range(N),N)
    flags = rng.choices((0,1),k=K)
    word = rng.choices(range(K),k=24)
    copies = [word[:11]+rng.choices(range(K),k=2)+word[11:] for _ in range(2)]
    seq = [rng.choices(range(K),k=15)+copies[0]+rng.choices(range(K),k=4)+copies[1]
           +rng.choices(range(K),k=2),
           rng.choices(range(K),k=20)+word+rng.choices(range(K),k=11)+word
           +rng.choices(range(K),k=2)]
    rows,seed,bridge = [],[],[]
    for inputs,start in zip(seq,START):
        deck = reset.copy()
        row = []
        word = 0
        for t,h in enumerate(inputs):
            row.append(deck[h])
            deck = deck[-K:]+deck[:-K]
            if flags[h]:
                word |= 1<<t
                deck[K:] = deck[K:][::-1]
        rows.append(row)
        seed.append(word>>start)
        bridge.append(word&((1<<start)-1))
    return rows,seed,bridge,sha256(bytes(reset+flags)).hexdigest()


if __name__=="__main__":
    planted,seed,bits,digest = fixture()
    fixed = solve(planted,seed,known=bits)
    assert "bridge" in fixed
    blind = solve(planted,seed)
    assert blind["status"]!="INFEASIBLE"
    print("Plant fixed",fixed["status"],"blind",blind["status"],flush=True)
    source = ROOT/"data/corpus.json"
    parent = HERE/"dense_propagated_result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    rows = [raw["W1"][25:98],raw["E2"][25:106]]
    seeds = sorted({tuple(b&((1<<n)-1) for b,n in zip(w["bits"],(57,60)))
                    for case in json.loads(parent.read_bytes())["results"].values()
                    for w in case["case"]["wins"]})
    assert len(seeds)==12
    negative = solve(rows,seeds[0],cap=5)
    assert negative["status"]!="OPTIMAL" and negative["status"]!="FEASIBLE"
    print("Cap-five cross-check",negative["status"],flush=True)
    results = {}
    for seed in seeds:
        result = solve(rows,seed)
        results[str(seed)] = result
        print(seed,result["status"],result["seconds"],flush=True)
    paths = (source,parent,HERE/"UNRESTRICTED_BRIDGE_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"unrestricted_bridge_result.json").write_text(json.dumps(dict(results=results,
        fixed=fixed,blind=blind,negative=negative,plant_hash=digest,hashes=hashes),indent=2)+"\n")
