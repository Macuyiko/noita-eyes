from collections import Counter,defaultdict
from itertools import combinations
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/phase_rule_compare/result.json",
         "experiments/phase_swap_nodouble/PLAN.md","experiments/phase_swap_nodouble/run.py"]


def phases(row,gate):
    output = [0]
    for t,v in enumerate(row[1:],1):
        if gate=="clock":
            flip = True
        elif gate=="27":
            flip = v==27
        else:
            flip = t>1 and row[t-1]%25==8 and v//25==3
        output.append(output[-1]^flip)
    return output


def possible(reads):
    moves = [(0,0),*combinations(range(4),2)]
    return [[a,b] for a,b in moves
            if all((b if slot==a else a if slot==b else slot) not in active
                   for _,_,slot,active in reads)]


def main():
    assert possible([("a",1,0,[0]),("b",1,1,[1])]) == [[0,1]]
    assert not possible([("a",1,0,[0,1]),("b",1,1,[0,1])])
    corpus,policy,prior = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    groups = next(p["groups"] for p in policy["policies"] if p["name"]=="full139")
    group_of = {(n,t+1):i for i,g in enumerate(groups) for n,t in g}
    results = []
    for branch in prior["cases"]:
        cover,part = branch["cover"],branch["partition"]
        by_symbol = defaultdict(list)
        for i,b in zip(cover,part,strict=True):
            by_symbol[b].extend((n,t+1) for n,t in groups[group_of["E4",i]])
        cases = {}
        for gate in ("clock","27","mixed"):
            phase = {n:phases(row,gate) for n,row in rows.items()}
            by = {}
            for symbol,cells in by_symbol.items():
                reads = [(n,t,symbol^phase[n][t-1],sorted(b^phase[n][t] for b in by_symbol))
                         for n,t in cells if t+1<len(rows[n])]
                by[symbol] = dict(reads=reads,possible=possible(reads))
            cases[gate] = by
        results.append(dict(cover=cover,partition=part,cases=cases))
    for name in ("clock","27","mixed"):
        print(name,Counter(any(not b["possible"] for b in r["cases"][name].values()) for r in results))
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
