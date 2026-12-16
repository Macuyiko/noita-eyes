import ast,json
from collections import deque
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
graphs = root/"experiments/chaocipher_slots/run.py"
search_file = root/"experiments/chaocipher_slot38_replay/run.py"
n = 83
budget = 250000
slot = 37


def defs(path,names,scope):
    parts = [x for x in ast.parse(path.read_bytes()).body
             if isinstance(x,ast.FunctionDef) and x.name in names]
    exec(compile(ast.Module(body=parts,type_ignores=[]),str(path),"exec"),scope)


def change(left,right,r):
    rotated = left[r:]+left[:r]
    updated = rotated[:1]+rotated[2:42]+rotated[1:2]+rotated[42:]
    shifted = [(p-r-1)%83 for p in right]
    active = tuple(sorted(slot if p==2 else p-1 if 2<p<=slot else p for p in shifted))
    return updated,active


def safe_extensions(safe):
    possible = set()
    for state in safe:
        for p in set(range(n))-set(state):
            view = tuple(sorted((*state,p)))
            if all(canon(part,n) in safe for part in combinations(view,len(state))):
                possible.add(canon(view,n))
    # All subsets are safe iff the larger set is safe. A double
    # reached using other active labels may move those subsets, so
    # directly follow the candidate graph to check closure.
    todo = set(possible)
    while todo:
        bad = {state for state in todo if any(canon(change(tuple(range(n)),state,r)[1],n)
                                             not in todo for r in state)}
        if not bad:
            break
        todo -= bad
    return todo,len(possible)


env = {"deque":deque,"combinations":combinations}
defs(graphs,{"canon","inverse","graph"},env)
canon,graph = env["canon"],env["graph"]
scope = {"change":change,"sys":sys,"BUDGET":budget}
defs(search_file,{"tree","search","verify"},scope)
search = scope["search"]

source = root/"data/corpus.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rng = Random(543)
test_right = min(graph(n,4,slot)[0])
deck = tuple(rng.sample(range(n),n))
control = []
active = test_right
for _ in range(22):
    r = rng.choice(active)
    control.append(deck[r])
    deck,active = change(deck,active,r)
gate = search([control],test_right)
assert gate["status"]=="SAT",gate

results = {}
for slot in range(37,26,-1):
    triple = graph(n,3,slot)[0]
    four = graph(n,4,slot)[0]
    safe = [triple,four]
    super_count = []
    while safe[-1]:
        bigger,possible = safe_extensions(safe[-1])
        super_count.append(possible)
        safe.append(bigger)
    cases = []
    for right in sorted(set().union(*safe)):
        prefix = search([raw["E1"][1:21]],right)
        entry = dict(right=right,prefix=prefix)
        if prefix["status"]=="SAT":
            entry["shared"] = search([row[1:] for row in raw.values()],right)
        cases.append(entry)
    statuses = {s:sum(c.get("shared",c["prefix"])["status"]==s for c in cases)
                for s in ("SAT","UNSAT","UNKNOWN")}
    results[slot] = dict(safe_counts=[len(x) for x in safe],
                         super_candidates=super_count,cases=cases,statuses=statuses)
    print(slot,results[slot]["safe_counts"],statuses,flush=True)
paths = (source,graphs,search_file,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
    gate=gate),indent=2)+"\n")
