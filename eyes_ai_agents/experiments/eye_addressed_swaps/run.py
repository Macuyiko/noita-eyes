from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/eye_addressed_swaps/PLAN.md","experiments/eye_addressed_swaps/run.py"]
MOD = 83


def trace(rows,d,reverse):
    states = {}
    for n,row in rows.items():
        at = list(range(MOD))
        phase = 0
        for t,v in enumerate(row[1:],1):
            states[n,t] = (phase,at[:])
            step = -d if reverse and phase else d
            w = (v+step)%MOD
            at[v],at[w] = at[w],at[v]
            phase ^= v==27
    return states


def build(rows,groups,states):
    adj = defaultdict(list)
    for g in groups:
        anchor = {}
        for n,t in g:
            cell = n,t+1
            p, at = states[cell]
            v = rows[n][t+1]
            first, a = anchor.setdefault(p,(cell,v))
            if first==cell:
                continue
            source = states[first][1]
            forward = [0]*MOD
            back = [0]*MOD
            for i,j in zip(source,at,strict=True):
                forward[i] = j
                back[j] = i
            adj[a].append((v,forward))
            adj[v].append((a,back))
    return adj


def choices(adj,root):
    valid = {}
    component = {root}
    stack = [root]
    while stack:
        for v,_ in adj[stack.pop()]:
            if v not in component:
                component.add(v)
                stack.append(v)
    for slot in range(MOD):
        assigned = {root:slot}
        stack = [root]
        occupied = {slot}
        consistent = True
        while stack and consistent:
            u = stack.pop()
            for v, mapping in adj[u]:
                target = mapping[assigned[u]]
                if v in assigned:
                    if assigned[v]!=target:
                        consistent = False
                        break
                elif target in occupied:
                    consistent = False
                    break
                else:
                    assigned[v] = target
                    occupied.add(target)
                    stack.append(v)
        if consistent:
            valid[slot] = assigned
    return component,valid


def screen(adj):
    checked = set()
    for v in sorted(adj):
        if v in checked:
            continue
        component,valid = choices(adj,v)
        if not valid:
            return dict(root=v,cards=sorted(component))
        checked.update(component)
    return None


def fixture():
    rows = {"a":[0,27,5,6,3,2,5,7,8,0],"b":[0,27,2,6,0,3,5,6,7,2]}
    reset = {v:(5*v+2)%MOD for v in range(MOD)}
    groups = defaultdict(list)
    for n,row in rows.items():
        deck = [0]*MOD
        for v,slot in reset.items():
            deck[slot] = v
        phase = 0
        for t,v in enumerate(row[1:]):
            groups[phase,deck.index(v)].append((n,t))
            other = (v+(-7 if phase else 7))%MOD
            deck[v],deck[other] = deck[other],deck[v]
            phase ^= v==27
    adj = build(rows,groups.values(),trace(rows,7,True))
    assert adj
    for v in adj:
        _,valid = choices(adj,v)
        assert all(reset[c]==s for c,s in valid[reset[v]].items())
    assert not choices({0:[(0,[(i+1)%MOD for i in range(MOD)])]},0)[1]


def main():
    fixture()
    corpus,policy = [json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows = {n:corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1036
    groups = {p["name"]:p["groups"] for p in policy["policies"]
              if p["name"] in ("full139","P4","P4_data")}
    results = []
    for d,reverse in itertools.product(range(1,MOD),(False,True)):
        states = trace(rows,d,reverse)
        witnesses = {name:screen(build(rows,g,states)) for name,g in groups.items()}
        results.append(dict(d=d,reverse=reverse,witnesses=witnesses))
    print(len(results),{p:sum(r["witnesses"][p] is None for r in results) for p in groups})
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
