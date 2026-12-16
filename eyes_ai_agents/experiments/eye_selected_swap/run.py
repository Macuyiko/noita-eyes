from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.involution_shuffle.run import close_inverse
from experiments.p4_swap_support.run import bound
from experiments.switch_decoder.run import roots_from

files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/eye_selected_swap/PLAN.md","experiments/eye_selected_swap/run.py",
         "experiments/involution_shuffle/run.py","experiments/p4_swap_support/run.py",
         "experiments/switch_decoder/run.py"]
corpus,policy = [json.loads((ROOT/p).read_bytes()) for p in files[:2]]
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
states = {cell:i for i,cell in enumerate((n,t) for n,row in rows.items() for t in range(len(row)+1))}
context = defaultdict(list)
phase = {}
for n,row in rows.items():
    q = 0
    for t,v in enumerate(row):
        i = states[n,t]
        context[q,v].append((i,i+1))
        phase[n,t] = q
        q ^= v==27
first = next(iter(rows))
reset = [(83*states[first,0]+v,83*states[n,0]+v,["reset",n,v])
         for n in rows if n!=first for v in range(83)]
for move,expected in [([1,0,2],"OPEN"),([1,2,0],"COLLISION")]:
    assert close_inverse(3,2,[[(0,1)]],[(i,3+j,None) for i,j in enumerate(move)])["status"]==expected
assert len(bound({i:i^1 for i in range(4)},{i:1 for i in range(4)})[1])==2
cases = {}
for p in policy["policies"]:
    name = p["name"]
    if name not in ("full139","P4","P4_data"):
        continue
    anchors = reset[:]
    for i,g in enumerate(p["groups"]):
        anchor = {}
        for n,t in g:
            node = 83*states[n,t]+rows[n][t]
            head = anchor.setdefault(phase[n,t],node)
            if head!=node:
                anchors.append((head,node,["read",i]))
    result = close_inverse(83,len(states),list(context.values()),anchors)
    support = None
    if result["status"]=="OPEN":
        root = roots_from(anchors+result["trace"],83*len(states)+2)
        decks = [[root(83*i+v) for v in range(83)] for i in range(len(states))]
        present = defaultdict(int)
        for i,deck in enumerate(decks):
            for slot in deck:
                present[slot] |= 1<<i
        support = []
        for key,moves in context.items():
            mapping = {}
            for a,b in moves:
                for x,y in zip(decks[a],decks[b],strict=True):
                    assert mapping.setdefault(x,y)==y
                    assert mapping.setdefault(y,x)==x
            _,clique = bound(mapping,present)
            if len(clique)>1:
                support.append([key,clique])
    cases[name] = dict(result=result,anchors=anchors,support=support)
    print(name,result["status"],len(result["trace"]),support,flush=True)
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,cases=cases))+"\n")
