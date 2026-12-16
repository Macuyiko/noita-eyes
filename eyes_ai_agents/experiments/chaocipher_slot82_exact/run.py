from hashlib import sha256
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
n = 83


def mapping(r):
    left = list(range(r,n))+list(range(r))
    left.insert(41,left.pop(1))
    return [left[(p-r-2)%n] for p in range(n)]


maps = [mapping(r) for r in range(n)]


def solve(row):
    model = cp_model.CpModel()
    active = [model.new_bool_var(f"active_{r}") for r in range(n)]
    for i in range(n):
        model.add(sum(active[(i+j)%n] for j in range(4))<=1)
    reads = [model.new_int_var(0,82,f"read_{t}") for t in range(len(row))]
    for read in reads:
        model.add_element(read,active,1)
    model.add(reads[0]==0)

    def transport(pos,r,t,eye):
        offset = model.new_int_var(0,82,f"offset_{t}_{eye}")
        wrap = model.new_bool_var(f"wrap_{t}_{eye}")
        model.add(offset==pos-r+83*wrap)
        displacement = model.new_int_var(1,42,f"drift_{t}_{eye}")
        model.add_element(offset,[42 if d==1 else 1 if 2<=d<=41 else 2
                                  for d in range(n)],displacement)
        after = model.new_int_var(0,82,f"after_{t}_{eye}")
        wrapped = model.new_bool_var(f"wrapped_{t}_{eye}")
        model.add(after==pos+displacement-83*wrapped)
        return after

    tracked = {}
    for t,eye in enumerate(row):
        if eye not in tracked:
            tracked[eye] = reads[t]
        for label,pos in list(tracked.items()):
            if eye==label:
                model.add(pos==reads[t])
            else:
                model.add(pos!=reads[t])
            if t+1<len(row):
                if eye==label:
                    after = model.new_int_var(0,82,f"after_read_{t}")
                    wrap = model.new_bool_var(f"wrap_read_{t}")
                    model.add(after==reads[t]+2-83*wrap)
                    tracked[label] = after
                else:
                    tracked[label] = transport(pos,reads[t],t,label)

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 25
    status = solver.solve(model)
    out = dict(status=solver.status_name(status),seconds=solver.wall_time,
               conflicts=solver.num_conflicts)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        out["reads"] = [solver.value(x) for x in reads]
        out["active"] = sorted(set(out["reads"]))
        anonymous = list(range(n))
        labels = {}
        reverse = {}
        for r,c in zip(out["reads"],row):
            token = anonymous[r]
            assert labels.setdefault(token,c)==c
            assert reverse.setdefault(c,token)==token
            anonymous = [anonymous[p] for p in maps[r]]
        unused = iter(sorted(set(range(n))-set(reverse)))
        out["key"] = [labels[i] if i in labels else next(unused) for i in range(n)]
        assert replay(row,out)["matched"]==len(row)
    return out


def replay(row,key):
    left = key["key"].copy()
    right = list(range(n))
    code = []
    for c in row:
        at = left.index(c)
        r = right[at]
        if r not in key["active"]:
            break
        code.append(r)
        left = left[at:]+left[:at]
        left.insert(41,left.pop(1))
        right = right[at+1:]+right[:at+1]
        right.insert(82,right.pop(2))
    return dict(matched=len(code),reads=code)


def plant():
    rng = Random(547)
    active = [0,4,9,15,24,35,46,57,70,77]
    left = rng.sample(range(n),n)
    right = list(range(n))
    row = []
    for t in range(48):
        r = rng.choice(active)
        at = right.index(r)
        row.append(left[at])
        left = left[at:]+left[:at]
        left.insert(41,left.pop(1))
        right = right[at+1:]+right[:at+1]
        right.insert(82,right.pop(2))
    return row


source = root/"data/corpus.json"
rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
synthetic = plant()
gate = solve(synthetic[:32])
print("plant",gate["status"],gate["seconds"],flush=True)
actual = None
if "key" in gate:
    gate["flank"] = replay(synthetic,gate)["matched"]-32
    w1 = rows["W1"]
    actual = solve(w1[20:52])
    print("actual",actual["status"],actual["seconds"],flush=True)
    if "key" in actual:
        actual["flank"] = replay(w1[20:],actual)["matched"]-32
paths = (source,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(plant=gate,plant_row=synthetic,
    actual=actual,hashes=hashes),indent=2)+"\n")
