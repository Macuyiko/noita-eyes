from collections import Counter
from functools import cache
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES=["data/corpus.json","experiments/projective_eye_maps/result.json",
       "experiments/projective_cycle_capacity/PLAN.md","experiments/projective_cycle_capacity/run.py"]
P=83


def cycle_type(mapping):
    seen=set()
    closed=[]
    paths=[]
    nodes=set(mapping)|set(mapping.values())
    for first in sorted(nodes-set(mapping.values())):
        n=0
        v=first
        while v not in seen:
            n+=1
            seen.add(v)
            if v not in mapping:
                break
            v=mapping[v]
        paths.append(n)
    for first in sorted(nodes-seen):
        if first in seen:
            continue
        n=0
        v=first
        while v not in seen:
            seen.add(v)
            v=mapping[v]
            n+=1
        assert v==first
        closed.append(n)
    return tuple(sorted(closed)),tuple(sorted(paths,reverse=True))


def types():
    out={(1,)*84:["identity"]}
    inv=[0]+[pow(i,-1,P) for i in range(1,P)]
    for t in range(P):
        for d in range(1,P):
            mapping={v:(-d*inv[(v+t)%P])%P if (v+t)%P else P for v in range(P)}
            mapping[P]=0
            shape,paths=cycle_type(mapping)
            assert not paths
            out.setdefault(shape,[t,d])
    return out


def admissible(closed,paths,types):
    @cache
    def fit(i,space):
        if i==len(paths):
            return True
        size=paths[i]
        tried=set()
        for j,v in enumerate(space):
            if v<size or v in tried:
                continue
            tried.add(v)
            left=tuple(sorted(space[:j]+space[j+1:]+(v-size,),reverse=True))
            if fit(i+1,left):
                return True
        return False
    out=[]
    for shape in types:
        space=list(shape)
        for k in closed:
            if k not in space:
                break
            space.remove(k)
        else:
            if fit(0,tuple(sorted(space,reverse=True))):
                out.append(shape)
    return out


def examine(maps,types,lookup):
    letters=[g for m in maps for g in (m,{v:k for k,v in m.items()})]
    counts=Counter()
    failure=None
    def walk(word,f):
        nonlocal failure
        if word:
            counts[len(word)]+=1
            if not lookup(cycle_type(f)):
                candidate=(len(word),word,sorted(f.items()))
                if failure is None or candidate<failure:
                    failure=candidate
                return
        if len(word)==5 or (failure is not None and len(word)>=failure[0]):
            return
        for i,g in enumerate(letters):
            if word and i==(word[-1]^1):
                continue
            next_f={a:g[b] for a,b in f.items() if b in g}
            if len(next_f)>=2:
                walk(word+(i,),next_f)
    walk((),{i:i for i in range(83)})
    return dict(counts=counts,witness=failure)


def main():
    corpus,r=[json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    assert sum(map(len,corpus["full"].values()))==1036
    shapes=types()
    @cache
    def lookup(shape):
        return admissible(*shape,shapes)
    assert lookup(cycle_type({0:1,1:0,2:3,3:4,4:2}))==[]
    assert lookup(cycle_type({i:(i+1)%83 for i in range(20)}))
    result={}
    for name,data in r["results"].items():
        maps=[dict(m) for m in data["maps"]]
        allowed=[lookup(cycle_type(m)) for m in maps]
        cases=[]
        for mask in (range(1,1<<len(maps)) if name=="registered" else [7]):
            selected=[i for i in range(len(maps)) if mask>>i&1]
            cases.append(dict(ids=selected,**examine([maps[i] for i in selected],shapes,lookup)))
        print(name,[[max(s) for s in a] for a in allowed],[(x["ids"],x["witness"] is not None) for x in cases],flush=True)
        result[name]=dict(allowed=allowed,cases=cases)
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,types=[[s,r] for s,r in shapes.items()],
                                                   results=result),indent=2)+"\n")


if __name__=="__main__":
    main()
