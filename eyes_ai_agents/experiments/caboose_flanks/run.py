from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/caboose_origin_certificate/result.json",
         "experiments/caboose_flanks/PLAN.md","experiments/caboose_flanks/run.py"]


def status(a,b,forward,back):
    if a in forward:
        return "hit" if forward[a]==b else "conflict"
    return "conflict" if b in back else "free"


def probe(a,i,b,j,side,sa,sb,forward,back):
    cells = []
    for k in range(12):
        u,v = (i-1-sa-k,j-1-sb-k) if side=="left" else (i+9+sa+k,j+9+sb+k)
        if not (1<=u<len(a) and 1<=v<len(b)):
            break
        x,y = a[u],b[v]
        cells.append([u,v,x,y,status(x,y,forward,back)])
    stop = next((i for i,c in enumerate(cells) if c[-1]=="conflict"),len(cells))
    return dict(side=side,skip=[sa,sb],cells=cells,compatible=stop,
                hits=sum(c[-1]=="hit" for c in cells[:stop]),
                totals=Counter(c[-1] for c in cells))


def main():
    assert [status(a,b,{3:4},{4:3}) for a,b in [(3,4),(1,2),(2,4),(3,2)]]==[
        "hit","free","conflict","conflict"]
    corpus,anchors = [json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    result = []
    for (a,i),(b,j) in combinations([c["cell"] for c in anchors["anchors"]],2):
        x,y = rows[a][i:i+9],rows[b][j:j+9]
        forward,back = dict(zip(x,y,strict=True)),dict(zip(y,x,strict=True))
        assert len(forward)==len(back)==6 and all(back[v]==k for k,v in forward.items())
        cases = [probe(rows[a],i,rows[b],j,side,sa,sb,forward,back)
                 for side in ("left","right")
                 for sa,sb in [(0,0),*((s,0) for s in range(1,4)),*((0,s) for s in range(1,4))]]
        result.append(dict(left=[a,i],right=[b,j],mapping=forward,cases=cases))
        best = max(cases,key=lambda c:(c["hits"],c["compatible"]))
        print(a,i,b,j,"best",best["side"],best["skip"],best["hits"],best["compatible"],
              "no-gap",[(c["side"],c["hits"],c["compatible"]) for c in cases if c["skip"]==[0,0]])
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,pairs=result),indent=2)+"\n")


if __name__=="__main__":
    main()
