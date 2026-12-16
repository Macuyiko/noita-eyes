from hashlib import sha256
import json
from pathlib import Path
from random import Random

from numba import njit
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"


@njit
def search(raw,right,slot,cap):
    length = len(raw)
    left = np.empty((length+1,83),dtype=np.int64)
    active = np.empty((length+1,len(right)),dtype=np.int64)
    label = np.full(83,-1,dtype=np.int64)
    card = np.full(83,-1,dtype=np.int64)
    next_choice = np.zeros(length+1,dtype=np.int64)
    undo = np.full(length,-1,dtype=np.int64)
    left[0] = np.arange(83)
    active[0] = right
    depth = 0
    maximum = 0
    visited = 1
    while depth>=0:
        if depth==length:
            return 1,visited,maximum,label
        if next_choice[depth]==len(right):
            next_choice[depth]=0
            depth-=1
            if depth>=0 and undo[depth]!=-1:
                token = undo[depth]
                label[token] = -1
                card[raw[depth]] = -1
            continue
        r = active[depth,next_choice[depth]]
        next_choice[depth]+=1
        token = left[depth,r]
        symbol = raw[depth]
        if label[token]!=symbol and (label[token]!=-1 or card[symbol]!=-1):
            continue
        undo[depth] = -1
        if label[token]==-1:
            undo[depth]=token
            label[token]=symbol
            card[symbol]=token
        for i in range(83):
            j = 1 if i==41 else i+1 if 1<=i<41 else i
            left[depth+1,i] = left[depth,(j+r)%83]
        for i in range(len(right)):
            p = (active[depth,i]-r-1)%83
            active[depth+1,i] = slot if p==2 else p-1 if 2<p<=slot else p
        active[depth+1].sort()
        depth+=1
        maximum = max(maximum,depth)
        visited+=1
        if visited>cap:
            return 2,visited,maximum,label
    return 0,visited,maximum,label


def encode(left,active,slot,n):
    rng = Random(54311)
    out = []
    for _ in range(n):
        i = rng.choice(active)
        out.append(left[i])
        left = left[i:]+left[:i]
        left.insert(41,left.pop(1))
        relative = [(x-i-1)%83 for x in active]
        mapping = list(range(83))
        mapping.insert(slot,mapping.pop(2))
        active = sorted(mapping.index(x) for x in relative)
    return out


def main():
    data = json.loads((here/"result.json").read_bytes())
    target = json.loads(source.read_bytes())["full"]["E1"][1:21]
    known = next(x["right"] for x in data["results"]["37"]["cases"] if len(x["right"])==4)
    assert search(np.array(encode(list(range(83)),known,37,24)),np.array(known),37,1000000)[0]==1
    for case in data["results"]["37"]["cases"]:
        if len(case["right"])==3:
            st,visited,depth,_ = search(np.array(target),np.array(case["right"]),37,250000)
            assert ("UNSAT","SAT","UNKNOWN")[st]==case["prefix"]["status"]
            assert visited==case["prefix"]["nodes"] and depth==case["prefix"]["deepest"]
    results = {}
    for s,item in data["results"].items():
        slot = int(s)
        out = []
        for case in item["cases"]:
            if case["prefix"]["status"]!="UNKNOWN":
                continue
            status,nodes,depth,key = search(np.array(target),np.array(case["right"]),slot,30000000)
            row = dict(right=case["right"],status=("UNSAT","SAT","UNKNOWN")[status],
                       nodes=nodes,depth=depth)
            if status==1:
                labels = key.tolist()
                remaining = iter(sorted(set(range(83))-set(labels)))
                row["left"] = [next(remaining) if v==-1 else v for v in labels]
            out.append(row)
        results[s]=out
        print(slot,[(x["status"],x["nodes"],x["depth"]) for x in out],flush=True)
    paths = (source,here/"result.json",here/"COMPILED_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (here/"compiled.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")


if __name__=="__main__":
    main()
