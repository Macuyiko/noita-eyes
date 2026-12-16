from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K,SHIFT = 83,39,39


def minimal(row):
    live = [sum(1<<((h-SHIFT*t)%N) for h in range(K)) for t in range(len(row))]
    failures = []
    for a in range(len(row)):
        domains,owner,assigned = {},{},{}

        def assign(eye,visited):
            mask = domains[eye]
            while mask:
                slot = mask&-mask
                mask ^= slot
                if slot in visited:
                    continue
                visited.add(slot)
                if slot not in owner or assign(owner[slot],visited):
                    owner[slot] = eye
                    assigned[eye] = slot
                    return True
            return False

        for b in range(a,len(row)):
            eye = row[b]
            domains[eye] = domains.get(eye,live[b])&live[b]
            prior = assigned.get(eye)
            if prior is not None and prior&domains[eye]:
                continue
            if prior is not None:
                del owner[prior]
            if not assign(eye,set()):
                if failures and failures[-1][1]==b:
                    failures.pop()
                failures.append((a,b))
                break
    return failures


def literal_possible(row):
    assigned = {}
    options = {}
    deck = list(range(N))
    for eye in row:
        live = set(deck[:K])
        options[eye] = options.get(eye,live)&live
        for _ in range(SHIFT):
            deck.insert(0,deck.pop())

    def visit(eye,seen):
        for slot in sorted(options[eye]-seen):
            seen.add(slot)
            if slot not in assigned or visit(assigned[slot],seen):
                assigned[slot] = eye
                return True
        return False
    return all(visit(eye,set()) for eye in sorted(options,key=lambda eye:len(options[eye])))


def greedy(row):
    intervals = minimal(row)
    disjoint = []
    hits = []
    for a,b in intervals:
        assert not literal_possible(row[a:b+1])
        assert literal_possible(row[a+1:b+1]) and literal_possible(row[a:b])
        if not hits or hits[-1]<a:
            disjoint.append((a,b))
            hits.append(b-1)
    assert all(any(a<=h<b for h in hits) for a,b in intervals)
    assert all(b<=c for (_,b),(c,_) in zip(disjoint,disjoint[1:]))
    return dict(intervals=intervals,hits=hits,dual=disjoint)


def tied(rows,inventory,gap):
    model = cp_model.CpModel()
    bits = [[model.new_bool_var("flip") for _ in r] for r in rows]
    for p,record in enumerate(inventory):
        for a,b in record["intervals"]:
            model.add_bool_or(bits[p][a:b])
    for d in range(24):
        x = d+2*(d>=gap)
        a = bits[1][d]
        for b in (bits[1][35+d],bits[0][x],bits[0][30+x]):
            model.add(a==b)
    model.minimize(sum(v for seq in bits for v in seq[:-1]))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 10
    verdict = solver.solve(model)
    assert verdict==cp_model.OPTIMAL
    witness = [[solver.value(bit) for bit in seq] for seq in bits]
    for p,record in enumerate(inventory):
        assert all(any(witness[p][a:b]) for a,b in record["intervals"])
    assert all(witness[1][d]==witness[1][35+d]==witness[0][d+2*(d>=gap)]
               ==witness[0][30+d+2*(d>=gap)] for d in range(24))
    return dict(bound=int(solver.objective_value),witness=witness)


source = ROOT/"data/corpus.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
full = {n:greedy(row[1:]) for n,row in raw.items()}
local_rows = [raw["W1"][40:96],raw["E2"][45:104]]
local = [greedy(row) for row in local_rows]
results = {gap:tied(local_rows,local,gap) for gap in (11,12)}
print("Full",[(n,len(c["intervals"]),len(c["hits"])) for n,c in full.items()],
      "bound",sum(len(c["hits"]) for c in full.values()),flush=True)
print("Local",[(len(c["intervals"]),len(c["hits"])) for c in local],
      {g:c["bound"] for g,c in results.items()},flush=True)
paths = (source,HERE/"ROTATION_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"rotation_result.json").write_text(json.dumps(dict(full=full,local=local,
    tied=results,hashes=hashes),indent=2)+"\n")
