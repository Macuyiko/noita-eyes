from hashlib import sha256
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K,SHIFT = 83,39,39


def pairs(row):
    required = set()
    last = {}
    for j,eye in enumerate(row):
        required.update((i,j,False) for i in range(max(0,j-4),j-1) if row[i]!=eye)
        if eye in last and 2<=j-last[eye]<=8:
            required.add((last[eye],j,True))
        last[eye] = j
    return sorted(required)


def moved(slot,flip):
    cut = (slot+SHIFT)%N
    return N+K-1-cut if flip and cut>=K else cut


def solve(rows,gap,known=None,extra=None,seconds=8):
    model = cp_model.CpModel()
    classes = [model.new_bool_var("class") for _ in range(K)]
    heads = [[model.new_int_var(0,K-1,"head") for _ in row] for row in rows]
    moves = [[model.new_bool_var("flip") for _ in row] for row in rows]
    for p,row in enumerate(heads):
        for t,head in enumerate(row):
            model.add_element(head,classes,moves[p][t])
            if known is not None:
                model.add(head==known[p][t])
    for i in range(24):
        offset = i+2*(i>=gap)
        a = heads[1][i]
        for b in (heads[1][35+i],heads[0][offset],heads[0][30+offset]):
            model.add(a==b)
    inventory = [pairs(row) for row in rows]
    if extra is not None:
        inventory = [sorted(set(a)|set(b)) for a,b in zip(inventory,extra)]
    for panel,checks in enumerate(inventory):
        memo = {}
        for i,j,equal in checks:
            pos = heads[panel][i]
            for t in range(i,j):
                name = (i,t)
                if name not in memo:
                    nxt = model.new_int_var(0,N-1,"next")
                    cut = model.new_int_var(0,N-1,"cut")
                    wrap = model.new_bool_var("wrap")
                    reserve = model.new_bool_var("reserve")
                    model.add(cut==pos+SHIFT-N*wrap)
                    model.add(cut>=K).only_enforce_if(reserve)
                    model.add(cut<K).only_enforce_if(~reserve)
                    model.add(nxt+cut==N+K-1).only_enforce_if(moves[panel][t],reserve)
                    model.add(nxt==cut).only_enforce_if(~moves[panel][t])
                    model.add(nxt==cut).only_enforce_if(~reserve)
                    memo[name] = nxt
                pos = memo[name]
            end = heads[panel][j]
            model.add(pos==end if equal else pos!=end)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    out = dict(status=solver.status_name(status),seconds=solver.wall_time,
               pairs=[len(s) for s in inventory],
               repeats=[sum(s[2] for s in row) for row in inventory])
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        out["heads"] = [[solver.value(h) for h in row] for row in heads]
        out["classes"] = [solver.value(c) for c in classes]
        for h,checks in zip(out["heads"],inventory):
            for i,j,equal in checks:
                pos = h[i]
                for t in range(i,j):
                    pos = moved(pos,out["classes"][h[t]])
                assert (pos==h[j])==equal
    return out


def plant(gap):
    rng = Random(56400+gap)
    classes = rng.choices((0,1),k=K)
    word = rng.choices(range(K),k=24)
    a,b = [word[:gap]+rng.choices(range(K),k=2)+word[gap:] for _ in range(2)]
    heads = [a+rng.choices(range(K),k=4)+b,word+rng.choices(range(K),k=11)+word]
    rows = []
    keys = []
    for seq in heads:
        deck = rng.sample(range(N),N)
        keys.extend(deck)
        row = []
        for h in seq:
            row.append(deck[h])
            deck = deck[-SHIFT:]+deck[:-SHIFT]
            if classes[h]:
                deck[K:] = reversed(deck[K:])
        rows.append(row)
    return rows,heads,sha256(bytes(keys+classes)).hexdigest()


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    target = [raw["W1"][40:96],raw["E2"][45:104]]
    results = {}
    for gap in (11,12):
        fixture,known,digest = plant(gap)
        control = solve(fixture,gap,known)
        assert "heads" in control
        result = solve(target,gap)
        results[gap] = dict(plant=control,plant_hash=digest,target=result)
        print(gap,result["status"],result["pairs"],result["repeats"],flush=True)
    paths = (source,HERE/"LOCAL_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"local_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
