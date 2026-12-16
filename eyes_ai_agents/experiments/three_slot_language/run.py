import hashlib
import itertools
import json
import math
import random
import runpy
from collections import Counter, defaultdict
from pathlib import Path
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/'data/corpus.json'
FIT=ROOT/'experiments/three_slot_joint_partition/all_93.json'
LANG=ROOT/'experiments/homophonic_language/language.py'
MODELS=runpy.run_path(str(LANG))
ANCHORS={'E2','E4','E5','W4'}
K=41
TIES=(('E2',41,'E2',76,30),('E4',59,'E5',60,31),('E4',70,'W4',73,32))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def groups(chart):
    leaf=defaultdict(list)
    for i,z in enumerate(chart):
        if 2*i+1 not in chart and 2*i+2 not in chart:
            leaf[z].append(i)
    return [grp for grp in leaf.values() if len(grp)>1]


def encode(chart,deck,word):
    cards=list(deck)
    result=[]
    for u in word:
        h,t,z=2*u+1,2*u+2,chart[u]
        result.append(cards[h])
        cards[h],cards[t],cards[z]=cards[z],cards[h],cards[t]
    return result


def physical(chart,deck,word,perm):
    slots=[0]+[i for u in perm for i in (2*u+1,2*u+2)]
    assert sorted(perm)==list(range(K))
    assert all(chart[perm[u]]==slots[z] for u,z in enumerate(chart))
    copy=[None]*83
    for a,b in enumerate(slots):
        copy[b]=deck[a]
    return encode(chart,copy,[perm[u] for u in word])


def pair_list(words,names,leaves):
    moves=[]
    for i,(name,word) in enumerate(zip(names,words)):
        if name in ANCHORS:
            continue
        for group in leaves:
            allowed=sorted(set(group)&set(word))
            moves.extend((i,a,b) for a,b in itertools.combinations(allowed,2))
    return np.asarray(moves,np.int32).reshape(-1,3)


def anchor_check(words,names):
    rows=dict(zip(names,words))
    assert all(rows[p][i:i+n]==rows[q][j:j+n] for p,i,q,j,n in TIES)


def plant(model,names,lengths,chart,repertoire,index,seed):
    rng=random.Random(seed)
    p0=8*len(model['values'])//10+3000*index
    flat=model['values'][p0:p0+sum(lengths)].tolist()
    assert len(flat)==1036
    offsets=np.cumsum([0,*lengths[:-1]]).tolist()
    name_at=dict(zip(names,offsets))
    unions=list(range(len(flat)))
    for p,i,q,j,n in TIES:
        a,b=name_at[p]+i,name_at[q]+j
        for d in range(n):
            assert unions[b+d]==b+d
            unions[b+d]=unions[a+d]
            flat[b+d]=flat[a+d]
    all_chars=defaultdict(list)
    for pos in sorted(set(unions)):
        all_chars[flat[pos]].append(pos)
    counts={c:1 for c in all_chars}
    while sum(counts.values())<len(repertoire):
        c=max((c for c in counts if counts[c]<len(all_chars[c])),
              key=lambda u:(len(all_chars[u])/(counts[u]+1),-u))
        counts[c]+=1
    actors=list(repertoire)
    rng.shuffle(actors)
    truth=[-1]*K
    by_site={}
    for c,loc in sorted(all_chars.items()):
        samples=[actors.pop() for i in range(counts[c])]
        for u in samples:
            truth[u]=c
        rng.shuffle(loc)
        for j,t in enumerate(loc):
            by_site[t]=samples[j%len(samples)]
    observed=[]
    plain=[]
    decks=[]
    ciphertext=[]
    transforms=[]
    try_leaves=groups(chart)
    for p,begin,n in zip(names,offsets,lengths):
        word=[by_site[unions[t]] for t in range(begin,begin+n)]
        true=flat[begin:begin+n]
        assert [truth[u] for u in word]==true
        perm=list(range(K))
        if p not in ANCHORS:
            for pool in try_leaves:
                used=sorted(set(word)&set(pool))
                shuffled=used.copy()
                rng.shuffle(shuffled)
                for x,y in zip(used,shuffled):
                    perm[x]=y
        inverse=[perm.index(u) for u in range(K)]
        seen=[inverse[u] for u in word]
        raw=rng.sample(range(83),83)
        cipher=encode(chart,raw,seen)
        assert physical(chart,raw,seen,perm)==cipher
        assert [truth[perm[u]] for u in seen]==true
        observed.append(seen)
        plain.append(true)
        decks.append(raw)
        ciphertext.append(cipher)
        transforms.append(perm)
    anchor_check(observed,names)
    assert len({i for w in observed for i in w})==len(repertoire)
    return dict(words=observed,plain=plain,truth=truth,permutations=transforms,
                decks=decks,ciphertext=ciphertext,seed=seed,source_start=p0)


def controls(words,names,leaves,seed):
    rng=random.Random(seed)
    fixed=set(range(K))-set(u for grp in leaves for u in grp)
    output=[]
    for name,word in zip(names,words):
        perm=list(range(K))
        if name not in ANCHORS:
            sol=sorted(set(word)&fixed)
            remap=sol.copy()
            rng.shuffle(remap)
            for a,b in zip(sol,remap):
                perm[a]=b
        output.append([perm[u] for u in word])
    anchor_check(output,names)
    return output


def split(words):
    cuts=[2*len(w)//3 for w in words]
    return [r[:n] for r,n in zip(words,cuts)],[r[n:] for r,n in zip(words,cuts)]


def features(training):
    tokens=[[K*p+c for c in row] for p,row in enumerate(training)]
    counts=np.bincount(np.concatenate(tokens),minlength=K*len(training)).astype(np.int32)
    grams=MODELS['windows'](tokens).astype(np.int32)
    ptr=np.zeros(len(counts)+1,np.int32)
    edges=[]
    for i in range(len(counts)):
        edges.extend(np.flatnonzero(np.any(grams==i,axis=1)).tolist())
        ptr[i+1]=len(edges)
    return grams,counts,ptr,np.asarray(edges,np.int32)


@njit(cache=True)
def gram(key,values,table,base):
    a,b,c,d=values
    return table[((key[a]*base+key[b])*base+key[c])*base+key[d]]


@njit(cache=True)
def prior(hist,mono):
    total=0.
    for c in range(len(hist)):
        total+=mono[c,hist[c]]
    return total


@njit(cache=True)
def anneal(grams,counts,ptr,edges,moves,repertoire,quad,mono,prob,seed,steps):
    np.random.seed(seed)
    alpha=len(prob)
    panels=len(counts)//K
    vec=np.cumsum(prob)
    across=np.empty(K,np.int32)
    for h in range(K):
        across[h]=min(np.searchsorted(vec,np.random.random()),alpha-1)
    forwards=np.empty((panels,K),np.int32)
    inverse=np.empty((panels,K),np.int32)
    key=np.empty(len(counts),np.int32)
    hist=np.zeros(alpha,np.int32)
    for p in range(panels):
        for h in range(K):
            forwards[p,h]=h
            inverse[p,h]=h
            key[p*K+h]=across[h]
            hist[across[h]]+=counts[p*K+h]
    terms=np.empty(len(grams),np.float64)
    for i in range(len(grams)):
        terms[i]=gram(key,grams[i],quad,alpha)
    total=np.sum(terms)+prior(hist,mono)
    best=total
    kept=across.copy()
    kp=forwards.copy()
    changed=np.empty(2*panels,np.int32)
    proposals=np.empty(2*panels,np.int32)
    previous=np.empty(2*panels,np.int32)
    stamps=np.zeros(len(grams),np.int32)
    todo=np.empty(len(grams),np.int32)
    new=np.empty(len(grams),np.float64)
    accepted=0
    for s in range(steps):
        select=np.random.random()
        px=-1
        b=-1
        if select<0.14 and len(moves):
            px,a,b = moves[np.random.randint(len(moves))]
            changed[0],changed[1]=px*K+a,px*K+b
            proposals[0],proposals[1]=key[changed[1]],key[changed[0]]
            count=2
        else:
            a=repertoire[np.random.randint(len(repertoire))]
            if select<0.30:
                b=repertoire[np.random.randint(len(repertoire))]
                if a==b or across[a]==across[b]:
                    continue
                letter=across[b]
            else:
                letter=np.random.randint(alpha)
                if letter==across[a]:
                    continue
            count=0
            for p in range(panels):
                changed[count],proposals[count]=p*K+inverse[p,a],letter
                count+=1
                if b>=0:
                    changed[count],proposals[count]=p*K+inverse[p,b],across[a]
                    count+=1
        before=prior(hist,mono)
        length=0
        for i in range(count):
            x=changed[i]
            previous[i]=key[x]
            hist[key[x]]-=counts[x]
            hist[proposals[i]]+=counts[x]
            key[x]=proposals[i]
            for j in range(ptr[x],ptr[x+1]):
                g=edges[j]
                if stamps[g]!=s+1:
                    stamps[g]=s+1
                    todo[length]=g
                    length+=1
        delta=prior(hist,mono)-before
        for i in range(length):
            n=todo[i]
            new[i]=gram(key,grams[n],quad,alpha)
            delta+=new[i]-terms[n]
        temp=15.*math.exp(math.log(0.5/15.)*s/max(steps-1,1))
        if delta>=0 or np.random.random()<math.exp(delta/temp):
            total+=delta
            accepted+=1
            for i in range(length):
                terms[todo[i]]=new[i]
            if px>=0:
                i,j=forwards[px,a],forwards[px,b]
                forwards[px,a],forwards[px,b]=j,i
                inverse[px,i],inverse[px,j]=b,a
            elif b>=0:
                across[a],across[b]=across[b],across[a]
            else:
                across[a]=letter
            if total>best:
                best=total
                kept=across.copy()
                kp=forwards.copy()
        else:
            for i in range(count):
                x=changed[i]
                hist[key[x]]-=counts[x]
                hist[previous[i]]+=counts[x]
                key[x]=previous[i]
    return best,kept,kp,accepted


@njit(cache=True,parallel=True)
def batch(grams,counts,ptr,edges,moves,repertoire,quad,mono,prob,seed):
    keys=np.empty((8,K),np.int32)
    perm=np.empty((8,9,K),np.int32)
    scores=np.empty(8,np.float64)
    moves_taken=np.empty(8,np.int32)
    for i in prange(8):
        x,y,z,a=anneal(grams,counts,ptr,edges,moves,repertoire,quad,mono,prob,seed+i,250000)
        keys[i],perm[i],scores[i],moves_taken[i]=y,z,x,a
    return keys,perm,scores,moves_taken


def decode(rows,keys,perm):
    return [[int(keys[perm[p][u]]) for u in row] for p,row in enumerate(rows)]


def fit(words,names,leaves,model,seed):
    training,reserve=split(words)
    grams,counts,ptr,edges=features(training)
    moves=pair_list(words,names,leaves)
    repertoire=np.array(sorted({u for row in words for u in row}),np.int32)
    mono=MODELS['monogram_table'](sum(map(len,training)),model['unigrams'])
    begin=monotonic()
    q,g,v,a=batch(grams,counts,ptr,edges,moves,repertoire,model['quad_scores'],mono,model['unigrams'],seed)
    keys=[]
    for i in range(8):
        score=MODELS['score_segments'](decode(training,q[i],g[i]),model)
        assert abs(score['total']-v[i])<1e-6
        keys.append(dict(map=q[i].tolist(),perm=g[i].tolist(),training=score,accepted=int(a[i]),seed=seed+i))
    chosen=max(range(8),key=lambda i:(keys[i]['training']['total'],-i))
    key=keys[chosen]
    decoded=decode(words,key['map'],key['perm'])
    return dict(frozen=decoded,restarts=keys,chosen=chosen,proposals=8*250000,seconds=monotonic()-begin,
                reserve=MODELS['score_segments'](split(decoded)[1],model))


def main():
    set_num_threads(6)
    raw=CORPUS.read_bytes()
    payload=json.loads(raw)
    names=payload['names']
    fit_raw=FIT.read_bytes()
    witness=json.loads(fit_raw)
    chart=witness['recipe']
    leaves=groups(chart)
    observed=[payload['full'][name] for name in names]
    assert sum(map(len,observed))==1036
    words=[witness['panels'][name]['word'] for name in names]
    decks=[witness['panels'][name]['deck'] for name in names]
    assert [encode(chart,deck,w) for deck,w in zip(decks,words)]==observed
    anchor_check(words,names)
    repertoire=sorted({u for row in words for u in row})
    assert len(repertoire)==37
    output=dict(corpus_sha256=sha(raw),witness_sha256=sha(fit_raw),code_sha256=sha(Path(__file__).read_bytes()),
                language_sha256=sha(LANG.read_bytes()),leaf_groups=leaves,cases=[])
    for m,mode in enumerate(MODELS['MODES']):
        model=MODELS['build_model'](mode)
        mode_data=dict(mode=mode,model_sha256=model['model_sha256'],source_sha256=model['normalized_sha256'],cases=[])
        output['cases'].append(mode_data)
        passed=True
        for i in range(2):
            source=plant(model,names,list(map(len,words)),chart,repertoire,i,120000+i+10*m)
            result=fit(source['words'],names,leaves,model,1209000+1000*m+32*i)
            reserve=split(result['frozen'])[1]
            true=split(source['plain'])[1]
            correct=sum(a==b for x,y in zip(reserve,true) for a,b in zip(x,y))
            result.update(kind='plant',index=i,source=source,reserve_correct=correct,
                          reserve_total=sum(map(len,true)))
            mode_data['cases'].append(result)
            passed &= correct>=0.9*sum(map(len,true))
            print(mode,'plant',i,correct,result['reserve']['per_character'],flush=True)
        mode_data['passed']=passed
        if passed:
            for i in range(5):
                other=words if i==0 else controls(words,names,leaves,1200400+i)
                result=fit(other,names,leaves,model,1205000+1000*m+32*i)
                result.update(kind='eyes' if i==0 else 'control',index=i)
                if i==0:
                    perm=result['restarts'][result['chosen']]['perm']
                    assert [physical(chart,d,w,p) for d,w,p in zip(decks,words,perm)]==observed
                    anchor_check([[p[u] for u in w] for p,w in zip(perm,words)],names)
                mode_data['cases'].append(result)
                print(mode,result['kind'],i,result['reserve']['per_character'],flush=True)
        dest=HERE/'result.json'
        tmp=dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
        tmp.replace(dest)


if __name__=='__main__':
    main()
