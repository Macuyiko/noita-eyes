from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
r=json.loads((here/"result.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows=json.loads((root/"data/corpus.json").read_bytes())["full"]
b03=json.loads((root/"evidence/full_fit.json").read_bytes())
banks=json.loads((root/"experiments/hidden_bank_partition/result.json").read_bytes())
pair=json.loads((root/"experiments/pair_route_construction/split.json").read_bytes())["candidate"]
hub={v:h for g,h in banks["banks"] for v in g}
lookup={(a,b):v for a,b,v in pair["lookup"]}
for n,row in rows.items():
    deck=b03["initial_deck"][:]
    for v,k in zip(row,b03["plaintexts"][n],strict=True):
        op=b03["operations"][k]
        assert [i for i,p in enumerate(b03["operations"]) if deck[p[0]]==v]==[k]
        deck=[deck[i] for i in op]
        assert deck[0]==v
    for name,key in (("six_bank",banks),("two_eye",pair)):
        deck=list(range(83))
        previous=-1
        for v,head in zip(row[1:],key["paths"][n],strict=True):
            assert deck[head]==v
            dest=hub[v] if name=="six_bank" else lookup[previous,v]
            assert head!=dest
            deck[head],deck[dest]=deck[dest],deck[head]
            previous=v

def groups(symbols,columns,skip=()):
    adj={x:set() for x in symbols}
    for i,col in enumerate(columns):
        if i not in skip:
            for v in col:
                adj[v].update(col)
    remaining=set(adj)
    result=[]
    while remaining:
        todo=[min(remaining)]
        seen=set(todo)
        while todo:
            neighbors=adj[todo.pop()]-seen
            seen.update(neighbors)
            todo.extend(neighbors)
        result.append(seen)
        remaining-=seen
    return result

words={"B03":b03["plaintexts"],"six_bank":banks["paths"],"two_eye":pair["paths"]}
anchors=[c["cell"] for c in json.loads((root/"experiments/caboose_origin_certificate/result.json").read_bytes())["anchors"]]
for name,c in r["results"].items():
    word=words[name]
    offset=name!="B03"
    counts=Counter(v for w in word.values() for v in w)
    for align,x in c["cases"].items():
        copies=anchors if align=="nine" else [(n,t) for n,t in anchors if n!="E1"]
        expected=[[word[n][t+k+(2 if align!="nine" and n=="W1" and k>=int(align) else 0)-offset]
                   for n,t in copies] for k in range(9 if align=="nine" else 24)]
        assert expected==x["columns"]
        components=groups(counts,x["columns"])
        assert len(components)==x["classes"]
        assert max(sum(counts[v] for v in s) for s in components)==x["largest"]
        assert all(len({x["quotient"][str(v)] for v in s})==1 for s in components)
        if "drop_max" in x:
            maxima=[]
            minima=[]
            for k in range(3):
                cases=[groups(counts,x["columns"],drop) for drop in combinations(range(24),k)]
                maxima.append(max(map(len,cases)))
                minima.append(min(max(sum(counts[v] for v in s) for s in c) for c in cases))
            assert maxima==x["drop_max"]
            print(name,align,"minimum dominant class size by drop count",minima)
print("PASS three physical replays, alignment coordinates and independent graph quotients")
