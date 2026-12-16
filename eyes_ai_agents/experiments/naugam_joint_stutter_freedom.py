"""Freeze fitted input tapes; permute only labels absent from all four training words."""
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
from math import factorial
import numpy as np
from naugam_joint_stutter_root import tape,rows,words,source,here,relations

src_key=here/"naugam_joint_stutter_root.json"
def summary(data):
    return dict(range=[int(min(data)),int(max(data))],median=float(np.median(data)),hist=dict(Counter(map(int,data))))

if __name__=="__main__":
    base=np.array(json.loads(src_key.read_bytes())["results"]["deck"])
    free=np.array(sorted(set(range(83))-set(np.concatenate(words).tolist())))
    free_slots=np.flatnonzero(np.isin(base,free))
    fitted=[tape(base,w) for w in words]
    ed=json.loads(relations.read_bytes())["results"]["weak"]["edges"]
    # Aggregate votes per raw-offset group separately; common rates scored jointly.
    rng=np.random.default_rng(2001)
    results={}
    for mode in ("locked","random"):
        full=[]
        training=[]
        width=[]
        for i in range(512):
            d=base.copy()
            if mode=="locked":d[free_slots]=rng.permutation(free)
            else:rng.shuffle(d)
            all_tapes={n:tape(d,np.array(r[1:])) for n,r in rows.items()}
            hs=[all_tapes[n][:k] for n,k in [("E1",49),("W1",49),("E4",42),("E5",42)]]
            if mode=="locked":assert all(np.array_equal(old,new) for old,new in zip(fitted,hs))
            training.append(int(np.count_nonzero(hs[0]!=hs[1])+np.count_nonzero(hs[2]!=hs[3])))
            votes=[int((all_tapes[n][t-1]-all_tapes[m][u-1])*pow(u-t,-1,83)%83) for n,t,m,u in ed]
            full.append(max(Counter(votes).values()))
            ts=np.concatenate([np.arange(len(v)) for v in all_tapes.values()])
            heads=np.concatenate(list(all_tapes.values()))
            width.append(min(np.count_nonzero(np.bincount((heads+ts*s)%83,minlength=83)) for s in range(83)))
        results[mode]=dict(training=summary(training),best_weak=summary(full),min_width=summary(width))
    print("free",len(free),results,flush=True)
    paths=(source,src_key,relations,Path(__file__),here/"naugam_joint_stutter_root.py")
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(free=free.tolist(),guaranteed_distinct_roots=factorial(len(free)),results=results,coordinates="All four previously fitted body prefixes exactly locked in first arm. Two 512-root samples, equal 83-rate evaluation budget, previously exposed weak ties. All complete corpus heads counted.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
