import ast,json
from hashlib import sha256
from itertools import combinations
from collections import deque
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = ROOT/"experiments/chaocipher_slots/run.py"
N = 83
BUDGET = 1000000


def safe_triples():
    definitions = [node for node in ast.parse(PREVIOUS.read_bytes()).body
                   if isinstance(node,ast.FunctionDef) and node.name in ("canon","inverse","graph")]
    scope = {"deque":deque,"combinations":combinations}
    exec(compile(ast.Module(body=definitions,type_ignores=[]),str(PREVIOUS),"exec"),scope)
    safe,_,_ = scope["graph"](N,3,38)
    assert len(safe)==2
    return sorted(safe)


def change(left,right,r):
    rotated = left[r:]+left[:r]
    updated = rotated[:1]+rotated[2:42]+rotated[1:2]+rotated[42:]
    shifted = tuple(sorted((p-r-1)%83 for p in right))
    out = tuple(sorted(38 if p==2 else p-1 if 2<p<=38 else p for p in shifted))
    return updated,out


def tree(rows):
    children = [{}]
    edges = []
    for row in rows:
        node = 0
        for label in row:
            if label not in children[node]:
                child = len(children)
                children[node][label] = child
                children.append({})
                edges.append((node,child,label))
            node = children[node][label]
    return edges


def search(rows,right,budget=BUDGET):
    edges = tree(rows)
    sys.setrecursionlimit(max(3000,len(edges)+100))
    anonymous = tuple(range(83))
    labels = [-1]*83
    holders = [-1]*83
    states = [None]*(len(edges)+1)
    states[0] = anonymous,right
    nodes,deepest = 0,0

    def visit(i):
        nonlocal nodes,deepest
        nodes += 1
        deepest = max(deepest,i)
        if nodes>budget:
            raise TimeoutError
        if i==len(edges):
            return True
        parent,child,label = edges[i]
        deck,active = states[parent]
        for r in active:
            slot = deck[r]
            existing = labels[slot]
            if existing!=label and (existing!=-1 or holders[label]!=-1):
                continue
            if existing==-1:
                labels[slot],holders[label] = label,slot
            states[child] = change(deck,active,r)
            if visit(i+1):
                return True
            if existing==-1:
                labels[slot]=holders[label]=-1
        return False

    try:
        found = visit(0)
    except TimeoutError:
        return dict(status="UNKNOWN",nodes=nodes,deepest=deepest,edges=len(edges))
    result = dict(status="SAT" if found else "UNSAT",nodes=nodes,deepest=deepest,edges=len(edges))
    if found:
        remaining = iter(i for i,v in enumerate(holders) if v==-1)
        result["left"] = [x if x!=-1 else next(remaining) for x in labels]
        verify(rows,right,result["left"])
    return result


def verify(rows,right,left):
    for row in rows:
        deck = tuple(left)
        active = right
        for x in row:
            r = deck.index(x)
            assert r in active
            deck,active = change(deck,active,r)


def plant(right):
    rng = Random(542)
    key = rng.sample(range(83),83)
    sample = []
    left,active = tuple(key),right
    for _ in range(32):
        r = rng.choice(active)
        sample.append(left[r])
        left,active = change(left,active,r)
    verify([sample],right,key)
    return sample


def main():
    triples = safe_triples()
    for right in triples:
        assert search([plant(right)],right)["status"]=="SAT"
    source = ROOT/"data/corpus.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    _,start,_,panel = min((len(set(row[t:t+32])),t,index,name)
                          for index,(name,row) in enumerate(raw.items())
                          for t in range(1,len(row)-30-1))
    local = raw[panel][start:start+32]
    assert len(local)==32
    results = {}
    for mode,rows in (("interior",[local]),("shared",[r[1:] for r in raw.values()])):
        cases = [search(rows,right) for right in triples]
        results[mode] = cases
        print(mode,[{k:v for k,v in case.items() if k!="left"} for case in cases],flush=True)
    paths = (source,PREVIOUS,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    output = dict(results=results,triples=triples,local=dict(panel=panel,window=[start,start+32]),
                  hashes=hashes)
    (HERE/"result.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__=="__main__":
    main()
