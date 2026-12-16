import json
import math
from collections import Counter
from pathlib import Path
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads

from residue import CORPUS, HERE, PREVIOUS, decode, plant, sha


N = 83
K = 37
S = 37
INV = pow(S,-1,N)
ONE = np.uint64(1)
HIGH = np.uint64((1<<19)-1)


@njit(cache=True)
def phase_bit(rank,head):
    p = ((head-rank)*INV)%N
    return p//64, ONE<<np.uint64(p%64)


@njit(cache=True)
def masks(policy):
    table = np.zeros((N,2,2),np.uint64)
    for r in range(N):
        for h in range(K):
            word,bit = phase_bit(r,h)
            table[r,policy[h],word] |= bit
    return table


@njit(cache=True)
def flip(table,head):
    for rank in range(N):
        word,bit = phase_bit(rank,head)
        table[rank,0,word] ^= bit
        table[rank,1,word] ^= bit


@njit(cache=True)
def rotate_join(ml,mh,pl,ph):
    low = (ml>>ONE)|((mh&ONE)<<np.uint64(63))|(pl<<ONE)|(ph>>np.uint64(18))
    high = ((mh>>ONE)|((ml&ONE)<<np.uint64(18))|(ph<<ONE)|(pl>>np.uint64(63)))&HIGH
    return low,high


@njit(cache=True)
def loss(rows,chart,table,previous):
    score=0
    lo=np.empty(6,np.uint64)
    hi=np.empty(6,np.uint64)
    for row in rows:
        lo[:] = ONE
        hi[:] = 0
        for i,c in enumerate(row):
            t=chart[c]
            ml,mh = table[t,0,0],table[t,0,1]
            pl,ph = table[t,1,0],table[t,1,1]
            dead_l,dead_h = ~(ml|pl),~(mh|ph)
            price = 3 if i<previous else 1
            for e in range(5,-1,-1):
                bl,bh=np.uint64(0),np.uint64(0)
                if e>=price:
                    bl,bh=lo[e-price]&dead_l,hi[e-price]&dead_h
                lo[e],hi[e] = rotate_join((lo[e]&ml)|bl,(hi[e]&mh)|bh,
                                             (lo[e]&pl)|bl,(hi[e]&ph)|bh)
            if (lo[5]|hi[5])==0:
                break
        e=0
        while e<6 and (lo[e]|hi[e])==0:
            e+=1
        score+=e
    return score


@njit(cache=True)
def one(rows,q,u,previous,seed,n=80000):
    np.random.seed(seed)
    q,u=q.copy(),u.copy()
    table=masks(u)
    current=loss(rows,q,table,previous)
    best=current
    best_q,best_u=q.copy(),u.copy()
    if best==0:
        return best,best_q,best_u,0
    for step in range(n):
        temperature=1.8*math.exp(-4.5*((step%20000)/20000))
        move=np.random.random()<0.79
        if move:
            a,b=np.random.randint(N),np.random.randint(N-1)
            if b>=a:
                b+=1
            q[a],q[b]=q[b],q[a]
        else:
            h=np.random.randint(K)
            flip(table,h)
            u[h]^=1
        proposal=loss(rows,q,table,previous)
        if proposal<=current or np.random.random()<math.exp((current-proposal)/temperature):
            current=proposal
            if current<best:
                best=current
                best_q,best_u=q.copy(),u.copy()
                if best==0:
                    return best,best_q,best_u,step+1
        elif move:
            q[a],q[b]=q[b],q[a]
        else:
            flip(table,h)
            u[h]^=1
        if (step+1)%20000==0:
            q,u=best_q.copy(),best_u.copy()
            current=best
            table=masks(u)
    return best,best_q,best_u,n


@njit(cache=True,parallel=True)
def batch(rows,q,u,previous,seed):
    stats=np.empty((8,2),np.int32)
    ranks=np.empty((8,N),np.int32)
    policies=np.empty((8,K),np.int32)
    for i in prange(8):
        a,b,c,d=one(rows,q,u,previous,seed+i)
        stats[i,0],stats[i,1]=a,d
        ranks[i],policies[i]=b,c
    return stats,ranks,policies


def reference(rows,q,u,previous):
    scores=Counter()
    for row in rows:
        active={0:0}
        for t,c in enumerate(row):
            after={}
            for p,old in active.items():
                h=(q[c]+p)%N
                if h<K:
                    directions=(u[h],)
                    extra=0
                else:
                    directions=(0,1)
                    extra=3 if t<previous else 1
                for sign in directions:
                    new=(p+S*(2*sign-1))%N
                    after[new]=min(after.get(new,3*len(row)),old+extra)
            active=after
        scores[min(active.values())]+=1
    return sum(min(cost,6)*count for cost,count in scores.items())


def verify_kernel():
    rng=np.random.default_rng(11961)
    for _ in range(96):
        chart=rng.permutation(N).astype(np.int32)
        selector=rng.integers(0,2,size=K,dtype=np.int32)
        table=masks(selector)
        for h in rng.integers(0,K,size=3):
            flip(table,h)
            selector[h]^=1
        assert np.array_equal(table,masks(selector))
        rows=rng.integers(0,N,size=(2,21),dtype=np.int32)
        previous=rng.integers(0,5)
        assert loss(rows,chart,table,previous)==reference(rows,chart,selector,previous)
    return 96


def main():
    set_num_threads(6)
    data=CORPUS.read_bytes()
    payload=json.loads(data)
    rows=[payload['full'][n][1:] for n in payload['names']]
    assert sum(map(len,rows))==1027
    previous=(HERE/'residue.json').read_bytes()
    fit=json.loads(previous)
    assert fit['corpus_sha256']==sha(data) and fit['code_sha256']==sha((HERE/'residue.py').read_bytes())
    source=(PREVIOUS/'result.json').read_bytes()
    orig=next(c for c in json.loads(source)['cases'] if (c['stage'],c['k'],c['s'],c['raw'])==('plant',K,S,1))
    control,truth=plant(rows,N,K,S,orig['seed'])
    assert truth==orig['known']
    known=np.array([r[:44] for r in control],np.int32)
    assert loss(known,np.array(truth['chart']),masks(np.array(truth['selector'])),24)==0
    output=dict(corpus_sha256=sha(data),previous_sha256=sha(previous),code_sha256=sha(Path(__file__).read_bytes()),
                differential=verify_kernel(),cases=[])
    longest=24
    for kind,sample in [('plant',control),('eyes',rows)]:
        seed=next(c for c in fit['cases'] if c['label']==f'{kind}_37_37_1_24')
        chart,selector = np.array(seed['chart'],np.int32),np.array(seed['selector'],np.int32)
        prev=24
        for d in range(28,45,4):
            if kind=='eyes' and d>longest:
                break
            prefix=np.array([r[:d] for r in sample],np.int32)
            start=monotonic()
            initial=reference(prefix,chart,selector,prev)
            assert initial==loss(prefix,chart,masks(selector),prev)
            stats,ranks,policies=batch(prefix,chart,selector,prev,1196000+d*8)
            saved=[]
            for j,(cost,n) in enumerate(stats):
                assert reference(prefix,ranks[j],policies[j],prev)==cost
                saved.append(dict(cost=int(cost),proposals=int(n),chart=ranks[j].tolist(),selector=policies[j].tolist()))
            i=min(range(len(saved)),key=lambda j:(saved[j]['cost'],j))
            item=dict(kind=kind,depth=d,previous=prev,initial=initial,best=saved[i]['cost'],index=i,restarts=saved,
                      seconds=monotonic()-start,prefix_sha256=sha(json.dumps(prefix.tolist()).encode()))
            if not item['best']:
                chart,selector=ranks[i],policies[i]
                heads=decode(sample,chart,selector,N,K,S)
                assert all(len(h)>=d for h in heads)
                item['first_unreadable_raw']=[len(h)+1 if len(h)<len(r) else None for r,h in zip(sample,heads)]
                prev=d
                if kind=='plant':
                    longest=d
            output['cases'].append(item)
            dest=HERE/'path.json'
            tmp=dest.with_suffix('.tmp')
            tmp.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
            tmp.replace(dest)
            print(kind,d,initial,item['best'],sum(stats[:,1]),item['seconds'],flush=True)
            if item['best']:
                break


if __name__=='__main__':
    main()
