from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.involution_shuffle.run import close_inverse
from experiments.switch_decoder.run import roots_from

files = ["data/corpus.json","experiments/eye_selected_swap/result.json",
         "experiments/eye_selected_swap/support.py","experiments/eye_selected_swap/SUPPORT_PLAN.md",
         "experiments/involution_shuffle/run.py","experiments/switch_decoder/run.py"]
corpus,prior = [json.loads((ROOT/p).read_bytes()) for p in files[:2]]
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
states = {cell:i for i,cell in enumerate((n,t) for n,row in rows.items() for t in range(len(row)+1))}
context = defaultdict(list)
for n,row in rows.items():
    q = 0
    for t,v in enumerate(row):
        i = states[n,t]
        context[q,v].append(i)
        q ^= v==27
transitions = [[(i,i+1) for i in moves] for moves in context.values()]


def deductions(decks):
    present = defaultdict(int)
    for i,deck in enumerate(decks):
        for v in deck:
            present[v] |= 1 << i
    extra = {}
    forced = []
    def distinct(a,b):
        return a!=b and bool(present[a]&present[b])
    for moves in context.values():
        edge = next(((i,c) for i in moves for c in range(83)
                     if distinct(decks[i][c],decks[i+1][c])),None)
        if edge is None:
            continue
        forced.append(edge)
        i,c = edge
        a,b = decks[i][c],decks[i+1][c]
        for j in moves:
            for k in range(83):
                x,y = decks[j][k],decks[j+1][k]
                for s,t,u in [(j,j+1,x),(j+1,j,y)]:
                    if u==a:
                        pair = 83*t+k,83*(i+1)+c
                    elif u==b:
                        pair = 83*t+k,83*i+c
                    elif distinct(u,a) and distinct(u,b):
                        pair = 83*s+k,83*t+k
                    else:
                        continue
                    l,r = pair
                    if decks[l//83][l%83]!=decks[r//83][r%83]:
                        extra.setdefault(pair,["support",i,c,s,t,k])
    return len(forced),[[x,y,why] for (x,y),why in extra.items()]


cases = {}
for name,case in prior["cases"].items():
    trace = case["anchors"] + case["result"]["trace"]
    history = []
    status = "UNKNOWN_CAP"
    for _ in range(6):
        root = roots_from(trace,83*len(states)+2)
        decks = [[root(83*i+v) for v in range(83)] for i in range(len(states))]
        count,new = deductions(decks)
        if not new:
            status = "OPEN"
            break
        result = close_inverse(83,len(states),transitions,trace+new)
        history.append(dict(forced=count,new=new,result=result))
        trace.extend(new+result["trace"])
        if result["status"]!="OPEN":
            status = result["status"]
            break
    cases[name] = dict(status=status,history=history)
    print(name,status,[(x["forced"],len(x["new"]),len(x["result"]["trace"])) for x in history],flush=True)
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"support.json").write_text(json.dumps(dict(hashes=hashes,cases=cases))+"\n")
