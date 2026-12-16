"""Search physical decks by repairing decoded head violations."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

from run import HERE, ROOT, Bridge, decode, turn

P,D,S,K,CENTER=83,33,8,41,40


@njit
def inspect(key,eye,word,bad,desired,state,origins):
    # Both directions use the same card IDs and center deck.
    cost=0
    count=0
    illegal=0
    unequal=0
    for side in range(2):
        reverse=side==0
        offset=41 if reverse else 0
        rot=-8 if reverse else 8
        drift=-33 if reverse else 33
        for j in range(P):
            x=key[(j+offset)%P]
            state[j]=x
            origins[x]=j
        start,end,stride=(39,-1,-1) if reverse else (40,len(eye),1)
        time=0
        for pos in range(start,end,stride):
            x=eye[pos]
            a=origins[x]
            h=(a+time*rot)%P
            word[pos]=h
            if h>=K:
                illegal+=1
                cost+=4+min(h-K+1,P-h)*0.08
                # Suggest swapping with a card currently readable.
                goal=min(K-1,max(0,h if h<62 else 0))
                bad[count]=x
                desired[count]=state[(goal-time*rot)%P]
                count+=1
            if pos>=70 and pos<96 and h!=word[pos-30]:
                unequal+=1
                target=word[pos-30]
                dist=abs(h-target)
                cost+=6+min(dist,P-dist)*0.05
                bad[count]=x
                desired[count]=state[(target-time*rot)%P]
                count+=1
            b=(a+drift)%P
            y=state[b]
            origins[x],origins[y]=b,a
            state[a],state[b]=y,x
            time+=1
    return cost,count,illegal,unequal


@njit
def anneal(key,eye,proposals,seed):
    np.random.seed(seed)
    word=np.empty(len(eye),np.int64)
    bad=np.empty(2*len(eye),np.int64)
    desired=bad.copy()
    state=np.empty(P,np.int64)
    origins=state.copy()
    inverse=np.argsort(key)
    cost,count,illegal,unequal=inspect(key,eye,word,bad,desired,state,origins)
    best=cost
    best_key=key.copy()
    best_counts=(illegal,unequal)
    for i in range(proposals):
        if best==0:
            break
        # Recompute current guides after a rejected proposal.
        if count<0:
            cost,count,illegal,unequal=inspect(key,eye,word,bad,desired,state,origins)
        if count and np.random.random()<0.70:
            j=np.random.randint(count)
            x=bad[j]
            y=desired[j] if np.random.random()<0.75 else np.random.randint(P)
        else:
            x,y=np.random.randint(P),np.random.randint(P)
        a,b=inverse[x],inverse[y]
        key[a],key[b]=y,x
        inverse[x],inverse[y]=b,a
        c,n,illegal,unequal=inspect(key,eye,word,bad,desired,state,origins)
        temp=7.0*(0.27/7.0)**(i/max(1,proposals-1))
        if c<=cost or np.random.random()<np.exp((cost-c)/temp):
            cost,count=c,n
            if c<best:
                best=c
                best_key=key.copy()
                best_counts=(illegal,unequal)
        else:
            key[a],key[b]=x,y
            inverse[x],inverse[y]=a,b
            count=-1
    return best,best_key,best_counts


def plant():
    rng=Random(5022026)
    key=rng.sample(range(P),P)
    heads=rng.choices(range(K),k=103)
    heads[70:96]=heads[40:66]
    deck=key.copy()
    output=[]
    for i,h in enumerate(heads):
        if i==40:
            center=deck.copy()
        deck,x=turn(deck,h,D,S)
        output.append(x)
    return output,center


def replay(w,key):
    words=decode(key,w[40:],D,S,K)
    assert len(words)==63
    bridge=Bridge(w,40,103,key,words,D,S,K)
    initial,word=bridge.replay(40,0,key)
    assert all(word[40+i]==word[70+i] for i in range(26))
    return initial,word


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    w,truth=plant()
    test=anneal(np.array(truth),np.array(w),0,1)
    assert test[0]==0
    replay(w,truth)
    frozen=HERE/"result.json"
    case=json.loads(frozen.read_bytes())["results"]["all26"]
    pair=case["best"][0]
    start_key=next(r["entry"] for r in case["calls"]
                   if (r["left"],r["right"])==tuple(pair))
    output={}
    for name,eyes in (("plant",w),("W1",rows["W1"])):
        records=[]
        for i in range(8):
            rng=Random(502900+i)
            if name=="plant":
                key=rng.sample(range(P),P)
            else:
                key=start_key.copy()
                for _ in range(i):
                    a,b=rng.sample(range(P),2)
                    key[a],key[b]=key[b],key[a]
            score,key,(illegal,unequal)=anneal(np.array(key),np.array(eyes),250000,502100+i)
            result=dict(score=score,center=key.tolist(),illegal=int(illegal),unequal=int(unequal))
            if score==0:
                initial,word=replay(eyes,key.tolist())
                result.update(initial=initial,word=word)
                if name=="W1":
                    result["frozen_common_reset"]={n:len(decode(initial,r,D,S,K)) for n,r in rows.items()}
            records.append(result)
            print(name,i,result["score"],result["illegal"],result["unequal"],flush=True)
        output[name]=records
    paths=(source,frozen,HERE/"REPAIR_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"repair_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
