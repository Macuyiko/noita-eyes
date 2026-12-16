from hashlib import sha256
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

from symbolic_tails import HERE,ROOT,N,K,SHIFT,FIT,ties,replay

START = (39,44)
TIME = 12


def common_length(rows):
    return next((i for i,(a,b) in enumerate(zip(*rows)) if a!=b),min(map(len,rows)))


def solve(rows,bits,gap,offset,blocks,starts=START,widths=FIT):
    model = cp_model.CpModel()
    classes = [model.new_bool_var(f"c{h}") for h in range(K)]
    alphabet = sorted(set().union(*map(set,rows)))
    root = {eye:model.new_int_var(0,N-1,f"initial{eye}") for eye in alphabet}
    model.add_all_different(root.values())
    common = common_length(rows)
    assert common<=min(starts)
    prefix = [model.new_int_var(0,K-1,"common") for _ in range(common)]
    reads = [prefix+[model.new_int_var(0,K-1,f"h{p}_{t}") for t in range(common,len(row))]
             for p,row in enumerate(rows)]
    for d,group in enumerate(ties(gap) if gap is not None else ()):
        for block in blocks if d==offset else (range(4),):
            heads = [reads[p][starts[p]+t] for p,t in (group[i] for i in block)]
            for h in heads[1:]:
                model.add(h==heads[0])

    def walk(row,heads,positions,first,last,stops):
        for t in range(first,last):
            eye = row[t]
            head = heads[t]
            model.add(positions[eye]==head)
            if t+1>=len(row):
                continue
            bit = model.new_bool_var("flip")
            model.add_element(head,classes,bit)
            for card,before in list(positions.items()):
                if stops[card]<=t:
                    del positions[card]
                    continue
                cut = model.new_int_var(0,N-1,"cut")
                wrap = model.new_bool_var("wrap")
                model.add(cut==before+SHIFT-N*wrap)
                after = model.new_int_var(0,N-1,"after")
                reserve = model.new_bool_var("reserve")
                model.add(cut>=K).only_enforce_if(reserve)
                model.add(cut<K).only_enforce_if(~reserve)
                model.add(after+cut==N+K-1).only_enforce_if(bit,reserve)
                model.add(after==cut).only_enforce_if(~bit)
                model.add(after==cut).only_enforce_if(~reserve)
                positions[card] = after
        return positions

    stops = [{eye:i for i,eye in enumerate(row)} for row in rows]
    all_stops = {eye:max(s.get(eye,-1) for s in stops) for eye in alphabet}
    fork = walk(rows[0],reads[0],root.copy(),0,common,all_stops)
    for p,(row,word,start,width) in enumerate(zip(rows,bits,starts,widths)):
        here = {eye:slot for eye,slot in fork.items() if stops[p].get(eye,-1)>=common}
        here = walk(row,reads[p],here,common,start,stops[p])
        layout = list(range(N))
        available = {eye:set(range(N)) for eye in here}
        frames = []
        end = start+width
        for i,eye in enumerate(row[start:end]):
            frames.append(layout[:K])
            available[eye].intersection_update(frames[-1])
            layout = layout[-SHIFT:]+layout[:-SHIFT]
            if word>>i&1:
                layout[K:] = layout[K:][::-1]
        if any(not s for s in available.values()):
            return dict(status="INFEASIBLE",seconds=0)
        for i,eye in enumerate(row[start:end]):
            h = reads[p][start+i]
            choices = [(entry,j) for j,entry in enumerate(frames[i]) if entry in available[eye]]
            model.add_allowed_assignments((here[eye],h),choices)
            model.add_element(h,classes,(word>>i)&1)
        positions = {}
        inverse = {slot:i for i,slot in enumerate(layout)}
        for eye,entry in here.items():
            if stops[p][eye]<end:
                continue
            after = model.new_int_var(0,N-1,"fixed-end")
            model.add_allowed_assignments((entry,after),[(s,inverse[s]) for s in sorted(available[eye])])
            positions[eye] = after
        walk(row,reads[p],positions,end,len(row),stops[p])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = TIME
    solver.parameters.random_seed = 570
    status = solver.solve(model)
    out = dict(status=solver.status_name(status),seconds=solver.wall_time,
               branches=solver.num_branches,common=common)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        used = {solver.value(pos):eye for eye,pos in root.items()}
        spare = iter(sorted(set(range(N))-root.keys()))
        deck = [used[i] if i in used else next(spare) for i in range(N)]
        flags = [solver.value(v) for v in classes]
        actual = [replay(row,deck,flags) for row in rows]
        for p,(h,w) in enumerate(actual):
            assert h==[solver.value(v) for v in reads[p]]
            assert (w>>starts[p])&((1<<widths[p])-1)==bits[p]
        out.update(key=[deck,flags],heads=[h for h,_ in actual],
                   key_hash=sha256(bytes(deck+flags)).hexdigest())
    return out


def plant():
    rng = Random(570)
    deck = rng.sample(range(N),N)
    classes = rng.choices((0,1),k=K)
    word = rng.choices(range(K),k=24)
    common = rng.choices(range(K),k=24)
    first = word.copy()
    first[16] = (first[16]+1)%K
    a,b = [w[:11]+rng.choices(range(K),k=2)+w[11:] for w in (first,word)]
    plain = [common+rng.choices(range(K),k=15)+a+rng.choices(range(K),k=4)+b+rng.choices(range(K),k=7),
             common+rng.choices(range(K),k=20)+word+rng.choices(range(K),k=11)+word+rng.choices(range(K),k=14)]
    rows,moves = [],[]
    for seq,start,n in zip(plain,START,FIT):
        layout = deck.copy()
        row = []
        bits = 0
        for t,h in enumerate(seq):
            row.append(layout[h])
            layout = layout[-SHIFT:]+layout[:-SHIFT]
            if classes[h]:
                if start<=t<start+n:
                    bits |= 1<<(t-start)
                layout[K:] = layout[K:][::-1]
        rows.append(row)
        moves.append(bits)
    return rows,moves,sha256(bytes(deck+classes)).hexdigest()


if __name__=="__main__":
    rows,bits,digest = plant()
    controls = {}
    for name,fixture in (("original",rows),("renamed",[[(17*x+5)%N for x in r] for r in rows])):
        control = solve(fixture,bits,11,16,((1,2,3),))
        assert control["status"]!="INFEASIBLE"
        controls[name] = control
        print("Plant",name,control["status"],flush=True)
    negative = solve([[0,0],[0,1]],[0,0],None,-1,(),(1,1),(1,1))
    assert negative["status"]=="INFEASIBLE"
    source = ROOT/"data/corpus.json"
    prior = HERE/"copy_repair_result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    results = {}
    if any("key" in c for c in controls.values()):
        rows = [raw[n][1:] for n in ("W1","E2")]
        for name,records in json.loads(prior.read_bytes())["results"].items():
            for record in records:
                if record["status"]!="SAT" or len(record["blocks"])!=1:
                    continue
                seed = record["tried"][-1]["seed"]
                case = solve(rows,seed,int(name),record["offset"],record["blocks"])
                if "key" in case:
                    deck,classes = case["key"]
                    case["frozen_lengths"] = {n:len(replay(r[1:],deck,classes)[0]) for n,r in raw.items()}
                label = f"{name},{record['offset']},{record['blocks'][0]}"
                results[label] = case
                print(label,case["status"],flush=True)
    paths = (source,prior,HERE/"symbolic_tails.py",HERE/"COMMON_RESET_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"common_reset_result.json").write_text(json.dumps(dict(results=results,controls=controls,
        negative=negative,plant_hash=digest,hashes=hashes),indent=2)+"\n")
