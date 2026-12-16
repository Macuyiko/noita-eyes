"""Can space positions alone retrieve word-initial excerpts of the archived English Grimm text?"""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from numba import njit

@njit
def scan(spaces,obs):
    length=len(obs);train=2*length//3;counts=np.zeros(3,np.int64)
    for start in range(len(spaces)-length+1):
        if start and not spaces[start-1]:continue
        counts[0]+=1
        table=np.full(length+1,-1,np.int64)
        # Negative constraints are represented by a final replay after binding the positives.
        for horizon,idx in [(train,1),(length,2)]:
            k=0;ok=True
            for t in range(horizon):
                if spaces[start+t]:
                    if k==0 or (table[k]>=0 and table[k]!=obs[t]):ok=False;break
                    table[k]=obs[t];k=0
                else:k+=1
            if ok:
                k=0
                for t in range(horizon):
                    if spaces[start+t]:k=0
                    else:
                        if table[k]==obs[t]:ok=False;break
                        k+=1
            if not ok:break
            counts[idx]+=1
    return counts

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'english_grimm_source/en_space.txt',Path(__file__)]
    source=' '.join(files[1].read_text().split());spaces=np.array([v==' ' for v in source])
    starts=np.r_[0,np.flatnonzero(spaces)+1];rows=json.loads(files[0].read_bytes())['full']
    out={};rng=np.random.default_rng(2013)
    for n,r in rows.items():
        w=np.array(r[1:]);s=int(rng.choice(starts[starts<=len(source)-len(w)]))
        codes=rng.integers(83,size=len(w)+1);k=0;plant=[]
        for flag in spaces[s:s+len(w)]:
            if flag:plant.append(codes[k]);k=0
            else:
                x=rng.integers(82);plant.append(x+(x>=codes[k]));k+=1
        a=scan(spaces,w).tolist();b=scan(spaces,np.array(plant)).tolist()
        assert b[2]>=1
        out[n]=dict(target=a,plant=b,planted_start=s)
    print(out)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,order=['source starts','survive first two-thirds','survive full'],coords='All nine raw1 bodies, previously exposed. Each panel can choose its own word-initial source offset and separator table. Only literal normalized space positions used. Training survivors all continue, unconditional scoring budget identical for plants.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

