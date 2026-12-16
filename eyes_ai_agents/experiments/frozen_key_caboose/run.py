from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from audit import decode,replay

FILES=["data/corpus.json","evidence/full_fit.json","experiments/hidden_bank_partition/result.json",
       "experiments/pair_route_construction/split.json","experiments/caboose_origin_certificate/result.json",
       "experiments/caboose_flanks/continuation.json",
       "experiments/frozen_key_caboose/PLAN.md","experiments/frozen_key_caboose/run.py","audit.py"]


def quotient(symbols,columns,skip=()):
    roots={v:v for v in symbols}
    def find(v):
        while roots[v]!=v:
            v=roots[v]
        return v
    for j,col in enumerate(columns):
        if j not in skip:
            for v in col:
                roots[find(v)]=find(col[0])
    return {v:find(v) for v in symbols}


def main():
    corpus,b03,banks,pairs,caboose,gaps=[json.loads((ROOT/p).read_bytes()) for p in FILES[:6]]
    rows=corpus["full"]
    assert sum(map(len,rows.values()))==1036
    words={}
    for n,row in rows.items():
        seq,error=decode(row,b03["initial_deck"],b03["operations"])
        assert error is None and seq==b03["plaintexts"][n]
        assert replay(seq,b03["initial_deck"],b03["operations"])==row
        words[n]=seq
    keys={"B03":words,"six_bank":banks["paths"],"two_eye":pairs["candidate"]["paths"]}
    anchors=[c["cell"] for c in caboose["anchors"]]
    copies=[(n,t) for n,t in anchors if n!="E1"]
    assert len(copies)==4
    columns={"nine":[[(n,t+k) for n,t in anchors] for k in range(9)]}
    for g in gaps["cases"]:
        k=g["boundary"]
        columns[str(k)]=[[(n,t+j+2*(n=="W1" and j>=k)) for n,t in copies] for j in range(24)]
    results={}
    for name,words in keys.items():
        offset=int(name!="B03")
        values=set().union(*map(set,words.values()))
        cases={}
        for align,cols in columns.items():
            decoded=[[words[n][t-offset] for n,t in c] for c in cols]
            q=quotient(values,decoded)
            counts=Counter(q[x] for word in words.values() for x in word)
            case=dict(equal=sum(len(set(c))==1 for c in decoded),columns=decoded,
                      classes=len(counts),largest=max(counts.values()),
                      quotient=q)
            if name=="B03" and align!="nine":
                case["drop_max"]=[max(len(set(quotient(values,decoded,drop).values()))
                                      for drop in combinations(range(len(cols)),k)) for k in range(3)]
            print(name,align,case["equal"],case["classes"],case["largest"],case.get("drop_max"),flush=True)
            cases[align]=case
        results[name]=dict(heads=len(values),cases=cases)
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")


if __name__=="__main__":
    main()
