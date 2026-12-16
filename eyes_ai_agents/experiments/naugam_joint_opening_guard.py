"""Fit the two stutters jointly inside Naugam's original fixed contiguous window."""
import json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
from numba import njit
from naugam_joint_stutter_root import tape,words,rows,here,source

@njit
def grade(d,ws):
    ts=[]
    bad=0
    distance=0
    for w in ws:
        t=tape(d,w)
        ts.append(t)
        for k,h in enumerate(t):
            pos=(33*h+8*k)%83
            if pos>40:
                bad+=1
                distance+=min(pos-40,83-pos,6)
    edits=np.count_nonzero(ts[0]!=ts[1])+np.count_nonzero(ts[2]!=ts[3])
    return edits,bad,6*(edits-14)+2*bad+distance*.25

@njit(nogil=True)
def seek(d,ws,seed):
    np.random.seed(seed)
    cur=d.copy()
    e,b,bestscore=grade(cur,ws)
    best=cur.copy()
    score=bestscore
    for k in range(160000):
        if k%20000==0:
            cur=best.copy()
            score=bestscore
        i,j=np.random.randint(83),np.random.randint(83)
        cur[i],cur[j]=cur[j],cur[i]
        e,b,new=grade(cur,ws)
        if new<bestscore:
            bestscore=new
            best=cur.copy()
            if e==14 and b==0:break
        temp=.18+2.5*(1-(k%20000)/20000)**2
        if new<=score or np.random.rand()<np.exp((score-new)/temp):
            score=new
        else:
            cur[i],cur[j]=cur[j],cur[i]
    return best,bestscore

if __name__=="__main__":
    src=here/"naugam_joint_opening_width.json"
    old=json.loads(src.read_bytes())
    perm=np.array(old["control_mapping"])
    res={}
    for arm in ("eyes","control"):
        ws=tuple(words) if arm=="eyes" else (words[0],words[1],perm[words[2]],perm[words[3]])
        d=np.array(old["results"][arm]["deck"])
        seek(d,ws,3003)
        with ThreadPoolExecutor(12) as pool:
            fits=list(pool.map(lambda seed:seek(d,ws,seed),range(3003,3027)))
        deck,score=min(fits,key=lambda item:item[1])
        e,b,_=grade(deck,ws)
        physical=[0]*83
        for i,c in enumerate(deck):physical[33*i%83]=int(c)
        def replay(word):
            cards=physical.copy()
            for c in word:
                i=cards.index(c)
                yield i
                j=(i+33)%83
                cards[i],cards[j]=cards[j],cards[i]
                cards=cards[-8:]+cards[:-8]
        heads=[list(replay(word)) for word in ws]
        assert sum(i>40 for hs in heads for i in hs)==b
        assert sum(x!=y for n in (0,2) for x,y in zip(heads[n],heads[n+1]))==e
        out=dict(edits=e,outside=b,perfect_runs=sum(sc==0 for _,sc in fits),physical_deck=physical)
        if arm=="eyes":
            out["first_outside_raw"]={n:next((i for i,h in enumerate(replay(row[1:]),1) if h>40),None) for n,row in rows.items()}
        res[arm]=out
        print(arm,{k:v for k,v in out.items() if k!="physical_deck"},flush=True)
    files=[Path(__file__),source,src,here/"naugam_joint_stutter_root.py",here/"naugam_common_circle_witness.py"]
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=res,coordinates=old["coordinates"],budget="24 restarts of 160000 swaps per arm, common seeds, stop on perfect physical fit, using own N2003 width-selected deck",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
