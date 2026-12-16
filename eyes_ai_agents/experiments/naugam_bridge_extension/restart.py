"""Bounded near-feasible key restarts for complete physical replay."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import numpy as np

from repair import HERE, ROOT, P, anneal, decode, plant, replay


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior=HERE/"repair_result.json"
    starting=json.loads(prior.read_bytes())["results"]
    output={}
    for n,eyes in (("plant",plant()[0]),("W1",rows["W1"])):
        incumbents=sorted((r for r in starting[n] if r["score"]>0),
                          key=lambda r:r["score"])[:3]
        outcomes=[]
        for i in range(24):
            key=incumbents[i%3]["center"].copy()
            rng=Random(502590+i)
            for _ in range(i//3):
                a,b=rng.sample(range(P),2)
                key[a],key[b]=key[b],key[a]
            score,deck,(illegal,unequal)=anneal(np.array(key),np.array(eyes),250000,502600+i)
            r=dict(score=score,center=deck.tolist(),illegal=int(illegal),unequal=int(unequal))
            outcomes.append(r)
            if score==0:
                initial,word=replay(eyes,deck.tolist())
                r.update(initial=initial,word=word)
                if n=="W1":
                    r["frozen_common_reset"]={p:len(decode(initial,a,33,8,41))
                                              for p,a in rows.items()}
                break
        output[n]=outcomes
        best=min(outcomes,key=lambda r:r["score"])
        print(n,len(outcomes),{k:v for k,v in best.items() if k not in ("center","initial","word")},flush=True)
    paths=(source,prior,HERE/"RESTART_PLAN.md",HERE/"repair.py",HERE/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"restart_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
