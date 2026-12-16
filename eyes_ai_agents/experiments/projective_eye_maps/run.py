import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES=["data/corpus.json","experiments/marker_policy_dependence/result.json",
       "experiments/caboose_flanks/continuation.json",
       "experiments/projective_eye_maps/PLAN.md","experiments/projective_eye_maps/run.py"]
MOD=83


def partial(x,y):
    f={}
    rev={}
    for a,b in zip(x,y,strict=True):
        assert f.setdefault(a,b)==b and rev.setdefault(b,a)==a
    return f


def prediction(mapping):
    pairs=list(mapping.items())
    x0,x1,x2=[x for x,y in pairs[:3]]
    y0,y1,y2=[y for x,y in pairs[:3]]
    failures=[]
    for x,y in pairs[3:]:
        left=(x-x0)*(x1-x2)*(y-y2)*(y1-y0)
        right=(y-y0)*(y1-y2)*(x-x2)*(x1-x0)
        if (left-right)%MOD:
            failures.append([x,y])
    return dict(anchor=pairs[:3],tested=len(pairs)-3,failures=failures)


def words(maps):
    alphabet=[m for f in maps for m in (f,{v:k for k,v in f.items()})]
    best=None
    count=0
    live=0
    def visit(word,f):
        nonlocal best,count,live
        if word:
            count+=1
            if len(f)>=4:
                live+=1
                fixed=[v for v,w in f.items() if v==w]
                moved=[(v,w) for v,w in f.items() if v!=w]
                if len(fixed)>=3 and moved:
                    value=(len(word),word,fixed,moved)
                    if best is None or value<best:
                        best=value
        if len(word)==5:
            return
        for i,g in enumerate(alphabet):
            if word and i==(word[-1]^1):
                continue
            next_f={x:g[y] for x,y in f.items() if y in g}
            if len(next_f)>=4:
                visit(word+(i,),next_f)
            else:
                count+=1
    visit((),{v:v for v in range(83)})
    return dict(words_examined=count,live=live,witness=best)


def main():
    assert not prediction({x:(4*x+7)%83 for x in range(10)})["failures"]
    assert words([{0:0,1:1,2:2,3:4}])["witness"]
    corpus,prior,gaps=[json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows=corpus["full"]
    assert sum(map(len,rows.values()))==1036
    maps={"registered":[partial(rows[a][i:i+L],rows[b][j:j+L]) for a,i,b,j,L in prior["maximal"]]}
    copies=(("E2",45),("E2",80),("W1",40),("W1",70))
    for g in gaps["cases"]:
        boundary=g["boundary"]
        aligned=[[rows[n][s+k+2*(n=="W1" and k>=boundary)] for k in range(24)] for n,s in copies]
        maps[f"caboose{boundary}"]=[partial(aligned[0],x) for x in aligned[1:]]
    result={}
    for name,group in maps.items():
        p=[prediction(g) for g in group]
        w=words(group)
        print(name,[(len(c["failures"]),c["tested"]) for c in p],w,flush=True)
        result[name]=dict(maps=[list(g.items()) for g in group],rank=p,composition=w)
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=result),indent=2)+"\n")


if __name__=="__main__":
    main()
