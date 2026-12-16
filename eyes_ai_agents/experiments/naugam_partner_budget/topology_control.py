"""Topology-matched calibration for the two positive timing certificates."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

import numpy as np

from timing import HERE, ROOT, score


def plant(rows,d,s,k):
    rng=Random(50421)
    initial=rng.sample(range(83),83)
    paths={}
    states={():initial}
    output={}
    for n,seq in rows.items():
        key=()
        eyes=[]
        for x in seq:
            child=key+(x,)
            if child not in states:
                options=set(range(k))-{h for node,h in paths.items() if node[:-1]==key}
                h=rng.choice(sorted(options))
                paths[child]=h
                deck=states[key].copy()
                j=(h+d)%83
                deck[h],deck[j]=deck[j],deck[h]
                states[child]=deck[-s:]+deck[:-s] if s else deck
            eyes.append(states[key][paths[child]])
            key=child
        output[n]=eyes
    for a,b in combinations(rows,2):
        # Test the complete common-prefix topology.
        ca=next((i for i,(x,y) in enumerate(zip(rows[a],rows[b])) if x!=y),
                min(len(rows[a]),len(rows[b])))
        cb=next((i for i,(x,y) in enumerate(zip(output[a],output[b])) if x!=y),
                min(len(output[a]),len(output[b])))
        assert ca==cb
    return output,np.argsort(initial)


def main():
    src=ROOT/"data/corpus.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    data={n:a[1:] for n,a in rows.items()}
    path=HERE/"timing_result.json"
    positives=[r for r in json.loads(path.read_bytes())["results"]["1"]
               if r["actual"][-1]["margin"]>0]
    control=[]
    for r in positives:
        d,s,k=[r[n] for n in ("d","s","k")]
        rows,true=plant(data,d,s,k)
        out=score(rows,d,s,k,true)
        assert len(out)==64 and all(q["margin"]<=0 for q in out)
        control.append(dict(params=[d,s,k],max_margin=max(q["margin"] for q in out)))
    print(control)
    paths=(src,path,HERE/"timing.py",Path(__file__))
    payload=dict(controls=control,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                          for p in paths})
    (HERE/"topology_control.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
