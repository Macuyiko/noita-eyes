"""Nine digit headers and two candidate four-digit fields under the shared uncut seeded recipe."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from seeded_three_class_stride import setup

HERE=Path(__file__).resolve().parent
SEED=1602763868


@njit
def suffixes(obs,forced,moves,digit,kd):
    n=len(digit);L=len(obs)
    tab=np.ones((L+1,n,n),np.bool_)
    for t in range(L-1,-1,-1):
        for c in range(n):
            read=False
            for v in obs[t]:
                if v==c:read=True
            for h in range(n):
                ok=False
                for k in range(3):
                    if forced[t] and k!=kd:continue
                    if read and ((k==kd)!=digit[h]):continue
                    if tab[t+1,c,moves[k,h]]:ok=True;break
                tab[t,c,h]=ok
    return tab


@njit
def visit(t,state,assign,obs,forced,moves,kd,tab,count,cap,word):
    for c,h in enumerate(state):
        if not tab[t,c,h]:return 0
    if t==len(obs):return 1
    if count[0]>=cap:return -1
    count[0]+=1
    h=state[obs[t,0]]
    for k in range(3):
        if forced[t] and k!=kd:continue
        if assign[h]>=0 and k!=assign[h]:continue
        if assign[h]<0 and k==kd:continue
        word[t]=k
        fresh=assign[h]<0
        if fresh:assign[h]=k
        res=visit(t+1,moves[k,state],assign,obs,forced,moves,kd,tab,count,cap,word)
        if res!=0:return res
        if fresh:assign[h]=-1
    return 0


def problem(rows,triple):
    obs=np.full((37,9),-1,np.int64);forced=np.zeros(37,np.bool_)
    obs[0]=[r[0] for r in rows];forced[0]=True
    for t in range(1,37):
        subset=[0]
        if 25<=t<29 or 33<=t<37:
            forced[t]=True;subset=[0,1,2] if triple and t<29 else [0,1]
        obs[t,:len(subset)]=[rows[i][t] for i in subset]
    return obs,forced


def solve(root,moves,obs,forced,kd,dig,cap):
    start=np.argsort(root);tags=np.where(dig,kd,-1)
    count=np.zeros(1,np.int64);word=np.zeros(len(obs),np.int64)
    tab=suffixes(obs,forced,moves,dig,kd)
    ret=visit(0,start,tags,obs,forced,moves,kd,tab,count,cap,word)
    out=dict(status=int(ret),nodes=int(count[0]))
    if ret==1:
        deck=root.copy()
        for t,k in enumerate(word):
            for c in obs[t]:
                if c>=0:
                    h=deck.tolist().index(c);assert tags[h]==k and (not forced[t] or dig[h])
            deck=deck[np.argsort(moves[k])]
        out.update(word=word.tolist(),tags=tags.tolist())
    return out


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data[n] for n in ('E1','W1','E2','W2','E3','W3','E4','W4','E5')]
    stream=setup(SEED);root=stream[0];moves=stream[1:4];initial=np.argsort(root)
    headers=initial[[r[0] for r in rows]]
    assert len(set(headers))==9 and rows[0][1:25]==rows[1][1:25]==rows[2][1:25] and rows[0][29:33]==rows[1][29:33]
    reports=[]
    for triple in (False,True):
        obs,forced=problem(rows,triple);records=[]
        for kd in range(3):
            for spare in sorted(set(range(83))-set(headers)):
                dig=np.isin(np.arange(83),list(headers)+[spare])
                ans=solve(root,moves,obs,forced,kd,dig,100000)
                records.append(dict(kd=kd,spare=spare,**ans))
        print(triple,{k:sum(r['status']==k for r in records) for k in (-1,0,1)},sum(r['nodes'] for r in records),flush=True)
        reports.append(records)
    rng=np.random.default_rng(1669);controls=[]
    for kd in range(3):
        obs,forced=problem(rows,True);digit=rng.choice(83,10,replace=False)
        dig=np.isin(np.arange(83),digit)
        tags=rng.choice([k for k in range(3) if k!=kd],83);tags[dig]=kd
        deck=root.copy();true=[]
        for t in range(len(obs)):
            n=int((obs[t]>=0).sum())
            h=rng.choice(digit,n,replace=False) if forced[t] else rng.choice(83,n,replace=False)
            obs[t,:n]=deck[h];k=tags[h[0]];true.append(int(k));deck=deck[np.argsort(moves[k])]
        result=solve(root,moves,obs,forced,kd,dig,100000)
        assert result['status']!=0
        # Independently replay the known path through every suffix domain.
        tab=suffixes(obs,forced,moves,dig,kd);st=initial.copy()
        for t,k in enumerate(true):
            assert tab[t,np.arange(83),st].all();st=moves[k,st]
        controls.append(dict(status=result['status'],nodes=result['nodes'],key_hash=hashlib.sha256(bytes(root.tolist()+tags.tolist()+moves.flatten().tolist())).hexdigest()))
    files=[source,Path(__file__),HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=reports,controls=controls,seed=SEED,coords='raw0 common header action, raw25:29 and33:37 E1/W1 forced digits, optional E2 raw25:29; full corpus previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':main()
