import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/marker_policy_dependence/result.json",
         "experiments/marker_flanks/PLAN.md","experiments/marker_flanks/run.py"]


def mapping(pairs):
    forward,back = {},{}
    for a,b in pairs:
        if forward.setdefault(a,b)!=b or back.setdefault(b,a)!=a:
            return None
    return forward,back


def classify(m,a,b):
    f,g = m
    if a not in f and b not in g:
        return "free"
    return "predicted" if f.get(a)==b else "contradicted"


def examine(a,i,b,j):
    lower = max(1-i,1-j)
    upper = min(len(a)-i,len(b)-j)
    values = {t:(a[i+t],b[j+t]) for t in range(lower,upper)}
    records = {}
    for start in range(lower,1):
        for end in range(1,upper+1):
            pairs = [values[k] for k in range(start,end) if k]
            m = mapping(pairs)
            if m is not None:
                records[start,end] = (classify(m,*values[0]),len(pairs)-len(m[0]))
            else:
                break
    maximal = [(s,e,kind,r) for (s,e),(kind,r) in records.items()
               if (s-1,e) not in records and (s,e+1) not in records]
    best = {}
    for kind in ("predicted","free","contradicted"):
        examples = [(s,e,r) for (s,e),(k,r) in records.items() if k==kind]
        if examples:
            best[kind] = max(examples,key=lambda x:(x[1]-x[0],x[2],-x[0]))
    one_sided = [(s,e,r) for (s,e),(kind,r) in records.items()
                 if kind=="predicted" and (s==0 or e==1)]
    return dict(maximal=maximal,best=best,
                one_sided=max(one_sided,key=lambda x:(x[1]-x[0],x[2]),default=None),
                values=values[0])


def main():
    assert classify(mapping([(5,6)]),5,6)=="predicted"
    assert classify(mapping([(5,6)]),7,8)=="free"
    assert classify(mapping([(5,6)]),7,6)=="contradicted"
    assert mapping([(5,6),(7,6)]) is None
    corpus,prior = [json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    groups = [c["raw"] for c in prior["cases"]["full139"] if c["odd"]!=[[27]]]
    assert len(groups)==2
    result = []
    for group in groups:
        pairs = []
        for (a,i),(b,j) in combinations(group,2):
            entry = examine(rows[a],i,rows[b],j)
            print(a,i,b,j,entry)
            pairs.append(dict(anchor=[[a,i],[b,j]],**entry))
        result.append(dict(group=group,pairs=pairs))
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,groups=result),indent=2)+"\n")


if __name__ == "__main__":
    main()
