"""Test whether relaxed matching permutations are useful physical key seeds."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=spec_from_file_location("head_capacity",HERE/"run.py")
c=module_from_spec(spec)
spec.loader.exec_module(c)

spec=spec_from_file_location("common_search",ROOT/"experiments/naugam_common_key/run.py")
common=module_from_spec(spec)
spec.loader.exec_module(common)


def seeds(rows,events):
    tree=c.layout(rows)
    seen=c.contains(*tree[:2])
    price=np.full((len(tree[0]),41),16,np.int64)
    price[0]=0
    used={}
    scratch=np.empty(83,np.int64)
    cache=np.empty(len(tree[0]),np.int64)
    for i in range(64):
        a,path=c.dynamic(*tree,seen,33,8,41,price)
        origin,_,_=c.assignment(a)
        key=np.argsort(origin)
        key_tuple=tuple(key.tolist())
        if key_tuple not in used:
            illegal,dist=common.evaluate(key,events,scratch,scratch.copy(),cache,cache.copy(),cache.copy())
            used[key_tuple]=(int(illegal),int(dist),i)
        over=c.demand(*tree,seen,path,origin,33,8,41)
        price=np.maximum(1,price+np.clip(over,-1,4))
        price[0]=0
    return sorted(used.items(),key=lambda r:(4*r[1][0]+0.08*r[1][1],r[1][2]))[:4],len(used)


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    path=ROOT/"experiments/naugam_common_key/result.json"
    prior=json.loads(path.read_bytes())["cases"]
    results={}
    for name,case in prior.items():
        start=int(name[3])
        data=case.get("data") or {n:r[start:] for n,r in rows.items()}
        limits=case["limits"]
        stages=[{n:r[:min(k,limits[n])] for n,r in data.items()} for k in (16,32,48,10000)]
        events=[common.trie(s)[2] for s in stages]
        keys,distinct=seeds(stages[-1],events[-1])
        trials=[]
        for i,(seed,metrics) in enumerate(keys):
            key=np.array(seed)
            progress=[]
            for j,e in enumerate(events):
                key,illegal,dist=common.anneal(key,e,80000,5039000+4*i+j)
                progress.append([int(illegal),int(dist),len(e)//2])
            record=common.report(key,data,limits,events[-1])
            record.update(seed=seed,seed_metrics=metrics,stages=progress)
            trials.append(record)
        selected=min(range(len(trials)),key=lambda i:4*trials[i]["illegal"]+0.08*trials[i]["distance"])
        b=case["trials"][case["selected"]]
        a=trials[selected]
        print(name,"distinct",distinct,"best seed",keys[0][1],
              "final",a["illegal"],a["distance"],"random",b["illegal"],b["distance"],flush=True)
        results[name]=dict(trials=trials,selected=selected,distinct=distinct)
    paths=(source,path,HERE/"SEED_PLAN.md",HERE/"run.py",
           ROOT/"experiments/naugam_common_key/run.py",Path(__file__))
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                         for p in paths})
    (HERE/"seed_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
