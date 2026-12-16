from hashlib import sha256
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K,SHIFT = 83,39,39
FIT = (58,61)


def ties(gap):
    return [((0,d+2*(d>=gap)),(0,30+d+2*(d>=gap)),(1,d),(1,35+d)) for d in range(24)]


def replay(row,reset,classes):
    positions = [reset.index(x) for x in range(N)]
    heads = []
    word = 0
    for t,eye in enumerate(row):
        head = positions[eye]
        if head>=K:
            break
        heads.append(head)
        bit = classes[head]
        word |= bit<<t
        cut = [(p+SHIFT)%N for p in positions]
        positions = [N+K-1-p if bit and p>=K else p for p in cut]
    return heads,word


def solve(rows,fixed,gap,widths=FIT):
    model = cp_model.CpModel()
    classes = [model.new_bool_var(f"class{h}") for h in range(K)]
    groups = ties(gap) if gap is not None else []
    alias = {cell:i for i,group in enumerate(groups) for cell in group}
    shared = [model.new_int_var(0,K-1,f"word{i}") for i in range(len(groups))]
    roots,reads = [],[]
    for panel,(row,word,width) in enumerate(zip(rows,fixed,widths)):
        stops = {eye:t for t,eye in enumerate(row)}
        known = {eye:set(range(N)) for eye in stops}
        deck = list(range(N))
        positions = []
        for t,eye in enumerate(row[:width]):
            live = deck[:K]
            positions.append(live)
            known[eye].intersection_update(live)
            deck = deck[-SHIFT:]+deck[:-SHIFT]
            if word>>t&1:
                deck[K:] = deck[K:][::-1]
        if any(not s for s in known.values()):
            return dict(status="INFEASIBLE",seconds=0,reason="empty-prefix-domain")
        root = {eye:model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(s)),
                        f"initial{panel}_{eye}") for eye,s in sorted(known.items())}
        roots.append(root)
        model.add_all_different(root.values())
        head = []
        for t in range(len(row)):
            if (panel,t) in alias:
                head.append(shared[alias[panel,t]])
            else:
                head.append(model.new_int_var(0,K-1,f"head{panel}_{t}"))
        reads.append(head)
        for t,eye in enumerate(row[:width]):
            allowed = [(slot,h) for h,slot in enumerate(positions[t]) if slot in known[eye]]
            model.add_allowed_assignments((root[eye],head[t]),allowed)
            model.add_element(head[t],classes,(word>>t)&1)
        where = {eye:model.new_int_var(0,N-1,f"boundary{panel}_{eye}")
                 for eye,last in stops.items() if last>=width}
        inverse = {slot:i for i,slot in enumerate(deck)}
        for eye,pos in where.items():
            model.add_allowed_assignments((root[eye],pos),
                                          [(slot,inverse[slot]) for slot in sorted(known[eye])])
        for t in range(width,len(row)):
            eye = row[t]
            model.add(where[eye]==head[t])
            bit = model.new_bool_var(f"move{panel}_{t}")
            model.add_element(head[t],classes,bit)
            for card,before in list(where.items()):
                if stops[card]==t:
                    del where[card]
                    continue
                cut = model.new_int_var(0,N-1,"cut")
                wrap = model.new_bool_var("wrap")
                model.add(cut==before+SHIFT-N*wrap)
                after = model.new_int_var(0,N-1,"after")
                if row[t+1]==card:
                    model.add(after==cut)
                else:
                    reserve = model.new_bool_var("reserve")
                    model.add(cut>=K).only_enforce_if(reserve)
                    model.add(cut<K).only_enforce_if(~reserve)
                    model.add(after+cut==N+K-1).only_enforce_if(bit,reserve)
                    model.add(after==cut).only_enforce_if(~bit)
                    model.add(after==cut).only_enforce_if(~reserve)
                where[card] = after
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 3
    solver.parameters.random_seed = 568
    status = solver.solve(model)
    case = dict(status=solver.status_name(status),seconds=solver.wall_time,
                branches=solver.num_branches)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        flags = [solver.value(c) for c in classes]
        resets,heads,words = [],[],[]
        for p,row in enumerate(rows):
            placed = {solver.value(pos):eye for eye,pos in roots[p].items()}
            spare = iter(sorted(set(range(N))-roots[p].keys()))
            deck = [placed[i] if i in placed else next(spare) for i in range(N)]
            decoded,word = replay(row,deck,flags)
            assert decoded==[solver.value(h) for h in reads[p]]
            assert word&((1<<widths[p])-1)==fixed[p]
            resets.append(deck)
            heads.append(decoded)
            words.append(word)
        assert all(len({heads[p][t] for p,t in group})==1 for group in groups)
        case.update(key=[resets,flags],heads=heads,bits=words,
                    key_hash=sha256(bytes(sum(resets,[])+flags)).hexdigest())
    return case


def plant(gap):
    rng = Random(568+gap)
    classes = rng.choices((0,1),k=K)
    word = rng.choices(range(K),k=24)
    a,b = [word[:gap]+rng.choices(range(K),k=2)+word[gap:] for _ in range(2)]
    inputs = [a+rng.choices(range(K),k=4)+b+rng.choices(range(K),k=7),
              word+rng.choices(range(K),k=11)+word+rng.choices(range(K),k=14)]
    resets = [rng.sample(range(N),N) for _ in range(2)]
    rows,moves = [],[]
    for seq,deck in zip(inputs,resets):
        deck = deck.copy()
        row = []
        bits = 0
        for i,head in enumerate(seq):
            row.append(deck[head])
            deck = deck[-SHIFT:]+deck[:-SHIFT]
            if classes[head]:
                bits |= 1<<i
                deck[K:] = deck[K:][::-1]
        rows.append(row)
        moves.append(bits)
    seeds = [bits&((1<<n)-1) for bits,n in zip(moves,FIT)]
    case = solve(rows,seeds,gap)
    case["plant_key_hash"] = sha256(bytes(sum(resets,[])+classes)).hexdigest()
    return case


if __name__=="__main__":
    negative = solve([[0,0],[1]],[0,0],None,(1,1))
    assert negative["status"]=="INFEASIBLE"
    source = ROOT/"data/corpus.json"
    prior = HERE/"dense_propagated_result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    rows = [raw["W1"][40:],raw["E2"][45:]]
    paths = (source,prior,HERE/"SYMBOLIC_TAIL_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    results = {}
    for name,record in json.loads(prior.read_bytes())["results"].items():
        gap = int(name)
        control = plant(gap)
        print("Plant",gap,control["status"],flush=True)
        assert control["status"]!="INFEASIBLE"
        tried = []
        if "key" in control:
            seeds = sorted({tuple(w["bits"]) for w in record["case"]["wins"]})
            for seed in seeds:
                case = solve(rows,seed,gap)
                tried.append(dict(seed=seed,case=case))
                print(gap,len(tried),case["status"],case["seconds"],flush=True)
                if "key" in case:
                    break
        results[gap] = dict(control=control,tried=tried)
    (HERE/"symbolic_tail_result.json").write_text(json.dumps(dict(results=results,negative=negative,
                                                                 hashes=hashes),indent=2)+"\n")
