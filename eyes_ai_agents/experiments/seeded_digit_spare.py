"""Simultaneously represent every possible tenth digit while choosing a reusable class chart."""
from pathlib import Path
import hashlib
import json
import numpy as np
from numba import njit
from seeded_digit_fields import SEED,setup,suffixes,problem

HERE=Path(__file__).resolve().parent


@njit
def joint(t,state,tags,obs,forced,moves,kd,tab,lo,hi,count,cap,word,answer):
    for c,h in enumerate(state):
        lo &= tab[t,c,h,0];hi &= tab[t,c,h,1]
        if (lo|hi)==0:return 0
    if t==len(obs):
        for h in range(83):
            if (lo if h<64 else hi)&(np.uint64(1)<<np.uint64(h%64)):
                answer[0]=h;break
        return 1
    if count[0]>=cap:return -1
    count[0]+=1
    h=state[obs[t,0]]
    for k in range(3):
        if forced[t] and k!=kd:continue
        if tags[h]>=0 and tags[h]!=k:continue
        a=lo;b=hi
        if tags[h]==-1:
            bit=np.uint64(1)<<np.uint64(h%64)
            if k==kd:
                if h<64:a&=bit;b=np.uint64(0)
                else:b&=bit;a=np.uint64(0)
            elif h<64:a&=~bit
            else:b&=~bit
        if (a|b)==0:continue
        word[t]=k;old=tags[h];tags[h]=k
        ret=joint(t+1,moves[k,state],tags,obs,forced,moves,kd,tab,a,b,count,cap,word,answer)
        if ret!=0:return ret
        tags[h]=old
    return 0


def solve(root,moves,obs,forced,kd,cap):
    start=np.argsort(root);headers=start[obs[0]]
    tab=np.zeros((len(obs)+1,83,83,2),np.uint64)
    for h in sorted(set(range(83))-set(headers)):
        dig=np.isin(np.arange(83),list(headers)+[h])
        one=suffixes(obs,forced,moves,dig,kd)
        tab[:,:,:,h//64]|=one.astype(np.uint64)<<np.uint64(h%64)
    tags=np.full(83,-1);tags[headers]=kd
    count=np.zeros(1,np.int64);word=np.zeros(len(obs),np.int64);answer=np.zeros(1,np.int64)
    full=np.uint64(0xffffffffffffffff)
    status=joint(0,start,tags,obs,forced,moves,kd,tab,full,full,count,cap,word,answer)
    out=dict(kd=kd,status=status,nodes=int(count[0]))
    if status==1:
        digit=set(headers)|{answer[0]};deck=root.copy()
        for t,k in enumerate(word):
            for c in obs[t]:
                if c>=0:
                    h=deck.tolist().index(c)
                    assert (h in digit)==(k==kd) and (h in digit or tags[h]==k)
                    assert not forced[t] or h in digit
            deck=deck[np.argsort(moves[k])]
        out.update(word=word.tolist(),spare=int(answer[0]))
    return out


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data[n] for n in ('E1','W1','E2','W2','E3','W3','E4','W4','E5')]
    s=setup(SEED);root=s[0];moves=s[1:4];results=[];controls=[]
    for triple in (False,True):
        obs,forced=problem(rows,triple)
        results.append([solve(root,moves,obs,forced,kd,50000000) for kd in range(3)])
        print(triple,[(r['status'],r['nodes']) for r in results[-1]],flush=True)
    obs,forced=problem(rows,False)
    first_only=[solve(root,moves,obs[:29],forced[:29],kd,50000000) for kd in range(3)]
    print("first field only",[(r["status"],r["nodes"]) for r in first_only],flush=True)
    rng=np.random.default_rng(1669)
    for kd in range(3):
        obs,forced=problem(rows,True);digit=rng.choice(83,10,replace=False)
        dig=np.isin(np.arange(83),digit);tags=rng.choice([k for k in range(3) if k!=kd],83);tags[dig]=kd
        deck=root.copy()
        for t in range(len(obs)):
            n=int((obs[t]>=0).sum());h=rng.choice(digit,n,replace=False) if forced[t] else rng.choice(83,n,replace=False)
            obs[t,:n]=deck[h];deck=deck[np.argsort(moves[tags[h[0]]])]
        hit=solve(root,moves,obs,forced,kd,50000000)
        assert hit['status']==1
        controls.append(dict(hit=hit,key_hash=hashlib.sha256(bytes(root.tolist()+tags.tolist()+moves.flatten().tolist())).hexdigest()))
    files=[source,Path(__file__),HERE/'seeded_digit_fields.py',HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,first_only=first_only,controls=controls,seed=SEED,coords='raw0 digits, E1/W1 raw25:29 and33:37 digits plus optional E2 raw25:29; uncut shared deck; preexposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':main()
