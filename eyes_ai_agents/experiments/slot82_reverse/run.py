import ast,json
from hashlib import sha256
from pathlib import Path

import numpy as np
from numba import njit

here = Path(__file__).resolve().parent
root = here.parents[1]
prior = root/"experiments/slot82_motifs/run.py"
source = root/"data/corpus.json"
plant_source = root/"experiments/chaocipher_slot82_exact/result.json"
definitions = ast.parse(prior.read_bytes()).body
scope = {"np":np,"njit":njit}
signature = next(x for x in definitions if isinstance(x,ast.FunctionDef) and x.name=="pattern")
exec(compile(ast.Module(body=[signature],type_ignores=[]),str(prior),"exec"),scope)
pattern = scope["pattern"]


@njit
def reverse(p,r):
    u = (p-r)%83
    d = 1 if u==43 else u-1 if 3<=u<=42 else (u-2)%83
    return (r+d)%83


scope["track"] = reverse
code = ast.unparse(next(x for x in definitions if isinstance(x,ast.FunctionDef) and x.name=="search"))
code = code.replace("r = position if depth else 0","r = (position - 2) % 83 if depth else 0")
code = code.replace("current[depth, i] == r","current[depth, i] == (r + 2) % 83")
code = code.replace("track(r, r) if i == x","r if i == x")
exec(compile(code,"<backward-slot82>","exec"),scope)
search = scope["search"]


def make_key(row,reads):
    cards = list(range(83))
    names = {}
    for c,r in zip(reversed(row),reversed(reads)):
        card = cards[(r+2)%83]
        assert names.setdefault(card,c)==c
        before = [0]*83
        for at,token in enumerate(cards):
            before[reverse(at,r)] = token
        cards = before
    unused = iter(sorted(set(range(83))-set(names.values())))
    return [names[i] if i in names else next(unused) for i in cards]


def replay(row,reads,key):
    left,right = key.copy(),list(range(83))
    for c,r in zip(row,reads):
        pos = right.index(r)
        assert left[pos]==c
        left = left[pos:]+left[:pos]
        left.insert(41,left.pop(1))
        right = right[pos+1:]+right[:pos+1]
        right.append(right.pop(2))


def left_flank(prefix,key,active):
    deck = key.copy()
    count = 0
    for label in reversed(prefix):
        position = deck.index(label)
        r = (position-2)%83
        if r not in active:
            break
        left = [0]*83
        for p,x in enumerate(deck):
            left[reverse(p,r)] = x
        deck = left
        count+=1
    return count


def solve(row,prefix=()):
    status,nodes,depth,reverse_reads = search(np.array(pattern(row[::-1])),30000000)
    result = dict(status=("UNSAT","SAT","UNKNOWN")[status],nodes=nodes,depth=depth)
    if status==1:
        reads = reverse_reads[::-1].tolist()
        active = sorted(set(reads))
        assert len(active)==1 or all((b-a)%83>=4 for a,b in zip(active,active[1:]+active[:1]))
        key = make_key(row,reads)
        replay(row,reads,key)
        result.update(reads=reads,key=key,active=active,
                      left_flank=left_flank(prefix,key,set(active)))
    print(result["status"],nodes,depth,result.get("left_flank"),flush=True)
    return result


rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
sample = json.loads(plant_source.read_bytes())["plant_row"]
assert search(np.array([0,1,0,1]),30000000)[0]==0
assert search(np.array([0,1,0]),30000000)[0]==1
gate = solve(sample[-32:],sample[:-32])
results = {"plant":gate}
if gate["status"]=="SAT":
    body = rows["W1"][1:]
    results["suffix"] = solve(body[-32:],body[:-32])
    results["full"] = solve(body)
paths = (source,plant_source,prior,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
