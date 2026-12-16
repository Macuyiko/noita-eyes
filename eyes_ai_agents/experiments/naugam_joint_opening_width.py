"""Joint opening alphabet fit. Normalize swap stride to +1, enumerate the spin rate."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from numba import njit
from naugam_joint_stutter_root import tape, words, rows, here, source

@njit
def grade(deck, words, rate):
    used=np.zeros(83,np.uint8)
    tapes=[]
    for word in words:
        heads=tape(deck,word)
        for t,h in enumerate(heads):
            used[(h+t*rate)%83]=1
        tapes.append(heads)
    edits=np.count_nonzero(tapes[0]!=tapes[1])+np.count_nonzero(tapes[2]!=tapes[3])
    return edits,int(np.count_nonzero(used))

@njit(nogil=True)
def seek(deck, words, rate, seed):
    np.random.seed(seed)
    cur=deck.copy()
    e,w=grade(cur,words,rate)
    best=cur.copy()
    score=3*e+w
    bestw=w if e==14 else 84
    for step in range(16000):
        a,b=np.random.randint(83),np.random.randint(83)
        cur[a],cur[b]=cur[b],cur[a]
        e,w=grade(cur,words,rate)
        new=3*e+w
        if e==14 and w<bestw:
            bestw=w
            best=cur.copy()
            if w<=41:break
        temp=.18+1.6*(1-(step%4000)/4000)**2
        if new<=score or np.random.rand()<np.exp((score-new)/temp):
            score=new
        else:
            cur[a],cur[b]=cur[b],cur[a]
    return best,bestw

if __name__=="__main__":
    prior=here/"naugam_joint_stutter_root.json"
    deck=np.array(json.loads(prior.read_bytes())["results"]["deck"])
    work=tuple(words)
    rng=np.random.default_rng(2003)
    # Keep common leading labels; relabel E4/E5 together, preserving their entire pair structure.
    perm=np.arange(83)
    movable=np.array(sorted(set(perm)-{66,5}))
    perm[movable]=rng.permutation(movable)
    arms={"eyes":work,"control":(work[0],work[1],perm[work[2]],perm[work[3]])}
    seek(deck,work,0,2003)
    result={}
    for name,wds in arms.items():
        with ThreadPoolExecutor(12) as pool:
            fits=list(pool.map(lambda s:seek(deck,wds,s,2003+s),range(83)))
        rate=min(range(83),key=lambda s:fits[s][1])
        d,width=fits[rate]
        e,w=grade(d,wds,rate)
        out=dict(rate=rate,edits=int(e),width=int(w),rates_with_witness=sum(x[1]<=41 for x in fits),deck=d.tolist())
        if name=="eyes":
            used={(int(i)+t*rate)%83 for r in rows.values() for t,i in enumerate(tape(d,np.array(r[1:])))}
            out.update(full_width=len(used),structural_guard=all((i+1+rate)%83 not in used for i in used))
        result[name]=out
        print(name,{k:v for k,v in out.items() if k!="deck"},flush=True)
    files=[source,prior,Path(__file__),here/"naugam_common_circle_witness.py",here/"naugam_joint_stutter_root.py"]
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=result,control_mapping=perm.tolist(),coordinates="Common raw1 reset, E1/W1 to raw50 exclusive and E4/E5 to raw43 exclusive. Full nine bodies used only after selection; retrospective.", budget="16000 swaps per rate per arm, stop rate upon 14 edits and width <=41; common target-derived starting deck favors target; control diagnostic only.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
