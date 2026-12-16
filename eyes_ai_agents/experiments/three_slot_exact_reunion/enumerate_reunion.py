import hashlib
import itertools
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/'three_slot_common_opening'
ORIGIN = HERE.parent/'three_slot_origin_extension'
CORPUS = HERE.parents[1]/'data/corpus.json'
sys.path.insert(0,str(PRIOR))
from audit import encode, read, transports


def sha(body):
    return hashlib.sha256(body).hexdigest()


@njit
def walk(deck,salt,chart,depth,word,fingerprint,reads,keys,used,outputs):
    k=len(chart)
    if depth==4:
        keys[word]=fingerprint
        used[word]=True
        outputs[word,:]=reads
        return
    for actor in range(k):
        h=2*actor+1
        t=h+1
        z=chart[actor]
        x,y,w=deck[h],deck[t],deck[z]
        if x in reads[:depth]:
            continue
        reads[depth]=x
        signature=fingerprint^salt[h,x]^salt[t,y]^salt[z,w]^salt[h,w]^salt[t,x]^salt[z,y]
        deck[h],deck[t],deck[z]=w,x,y
        walk(deck,salt,chart,depth+1,k*word+actor,signature,reads,keys,used,outputs)
        deck[h],deck[t],deck[z]=x,y,w


@njit
def terminal(word,chart):
    k=len(chart)
    digits=np.empty(4,np.int32)
    for t in range(3,-1,-1):
        digits[t]=word%k
        word//=k
    deck=np.arange(2*k+1,dtype=np.uint8)
    for t in range(4):
        u=digits[t]
        h=2*u+1
        z=chart[u]
        deck[h],deck[h+1],deck[z]=deck[z],deck[h],deck[h+1]
    return deck


@njit
def pair_counts(chart,keys,ordered,outputs,patterns):
    tally=np.zeros(len(patterns),np.int64)
    candidates=np.zeros(len(patterns),np.int64)
    examples=np.full((len(patterns),24,2),-1,np.int64)
    same_hash_pairs=0
    group_n=0
    max_group=0
    i=0
    while i<len(ordered):
        a=i+1
        while a<len(ordered) and keys[ordered[a]]==keys[ordered[i]]:
            a+=1
        size=a-i
        group_n+=1
        max_group=max(max_group,size)
        same_hash_pairs+=size*(size-1)//2
        for b in range(i,a):
            left=ordered[b]
            for c in range(b+1,a):
                right=ordered[c]
                mask=0
                inverse=0
                for x in range(4):
                    for y in range(4):
                        if outputs[left,x]==outputs[right,y]:
                            mask|=1<<(4*x+y)
                            inverse|=1<<(4*y+x)
                for j in range(len(patterns)):
                    want=patterns[j]
                    if mask!=want and inverse!=want:
                        continue
                    candidates[j]+=1
                    if not np.array_equal(terminal(left,chart),terminal(right,chart)):
                        continue
                    seen=tally[j]
                    if seen<examples.shape[1]:
                        if mask==want:
                            examples[j,seen,0],examples[j,seen,1]=left,right
                        else:
                            examples[j,seen,0],examples[j,seen,1]=right,left
                    tally[j]+=1
        i=a
    return tally,candidates,examples,same_hash_pairs,group_n,max_group


def mask(left,right):
    return sum(1<<(4*i+j) for i,a in enumerate(left) for j,b in enumerate(right) if a==b)


def digits(number,k):
    number=int(number)
    word=[]
    for _ in range(4):
        word.append(number%k)
        number//=k
    return word[::-1]


def literal(word,chart):
    deck=list(range(2*len(chart)+1))
    observed=[]
    moves=transports(chart)
    for actor in word:
        observed.append(deck[2*actor+1])
        deck=[card for _,card in sorted(zip(moves[actor],deck))]
    return tuple(deck),observed


def run(chart,patterns,seed):
    n=len(chart)*2+1
    k=len(chart)
    rng=np.random.default_rng(seed)
    salt=rng.integers(0,1<<64,size=(n,n),dtype=np.uint64)
    keys=np.empty(k**4,np.uint64)
    used=np.zeros(k**4,np.bool_)
    outputs=np.empty((k**4,4),np.uint8)
    start=np.arange(n,dtype=np.uint8)
    walk(start,salt,np.asarray(chart,np.int32),0,0,np.bitwise_xor.reduce(salt.diagonal()),
         np.empty(4,np.uint8),keys,used,outputs)
    valid=np.flatnonzero(used)
    ordered=valid[np.argsort(keys[valid],kind='stable')]
    tally,candidates,examples,pairs,groups,max_group=pair_counts(
        np.asarray(chart,np.int32),keys,ordered,outputs,np.asarray(patterns,np.int32))
    checked=[]
    for pat,subset in zip(patterns,examples):
        saved=[]
        for left,right in subset:
            if left<0:
                break
            a,b=digits(left,k),digits(right,k)
            end_a,read_a=literal(a,chart)
            end_b,read_b=literal(b,chart)
            assert end_a==end_b and len(set(read_a))==len(set(read_b))==4
            assert mask(read_a,read_b)==pat
            saved.append(dict(words=[a,b],read_origins=[read_a,read_b],terminal=list(end_a)))
        checked.append(saved)
    return dict(words=k**4,distinct_read_words=len(valid),same_hash_pairs=pairs,
                hash_groups=groups,largest_hash_group=max_group,tally=tally.tolist(),
                candidates=candidates.tolist(),examples=checked)


def small_oracle(patterns):
    out=[]
    for chart in ([0,1,2,3],[0,0,0,0],[0,1,4,0],[0,1,3,5],[0,0,1,3]):
        result=run(chart,patterns,1204001)
        groups=defaultdict(list)
        for word in itertools.product(range(len(chart)),repeat=4):
            state,observed=literal(word,chart)
            if len(set(observed))==4:
                groups[state].append(observed)
        exact=[0]*len(patterns)
        for group in groups.values():
            for a,b in itertools.combinations(group,2):
                m,inv=mask(a,b),mask(b,a)
                for index,p in enumerate(patterns):
                    exact[index]+=p in (m,inv)
        assert exact==result['tally']
        assert sum(map(len,groups.values()))==result['distinct_read_words']
        out.append(dict(chart=chart,exact=exact,groups=len(groups)))
    return out


def main():
    start=time.perf_counter()
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036 and full['E1'][1:25]==full['W1'][1:25]
    prior_raw=(PRIOR/'result.json').read_bytes()
    origin_raw=(ORIGIN/'common.json').read_bytes()
    prior,origin=map(json.loads,(prior_raw,origin_raw))
    assert prior['corpus_sha256']==origin['corpus_sha256']==sha(raw)
    chart=prior['chart']
    pairs=[]
    for lo,hi in ((25,29),(33,37)):
        left,right=[full[k][lo:hi] for k in ('E1','W1')]
        assert len(set(left))==len(set(right))==4 and all(a!=b for a,b in zip(left,right))
        pairs.append(dict(raw=[lo,hi],left=left,right=right,mask=mask(left,right)))
    patterns=[p['mask'] for p in pairs]+[mask([0,1,2,3],[1,0,3,2])]
    tiny=small_oracle(patterns)
    census=run(chart,patterns,1204002)
    fit=next(c for c in origin['cases'] if c['kind']=='eyes' and c['depth']==52)
    moves=transports(chart)
    resumed=[]
    for cut in (25,29,33,37,50):
        decoded=[read(full[k][1:cut],fit['deck'],moves) for k in ('E1','W1')]
        assert all(len(w)==cut-1 for w,_ in decoded)
        a,b=[state for _,state in decoded]
        resumed.append(dict(raw_before=cut,agreeing_slots=sum(x==y for x,y in zip(a,b))))
    result=dict(corpus_sha256=sha(raw),prior_sha256=sha(prior_raw),fit_sha256=sha(origin_raw),
                chart_sha256=sha(bytes(chart)),code_sha256=sha(Path(__file__).read_bytes()),
                burst_patterns=pairs,patterns=patterns,tiny=tiny,census=census,
                fitted_agreements=resumed,seconds=time.perf_counter()-start)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print({key:census[key] for key in census if key!='examples'},resumed,flush=True)


if __name__=='__main__':
    main()
