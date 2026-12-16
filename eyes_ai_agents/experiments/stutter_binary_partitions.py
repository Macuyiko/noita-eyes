"""Exact binary class partition search under necessary synchronized closure."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit
from allomorph_transcribing import find
from stutter_source_closure import closure

HERE = Path(__file__).resolve().parent
DIFF = [0,1,2,3,8,9,10,11]


@njit
def allowed(pt, ct, classes, n):
    length = pt.shape[1]
    size = length*n
    par = np.arange(size)
    nxt = np.full(size,-1)
    end = np.arange(size)
    letters = np.full(size,-1)
    prev = np.full(np.max(pt)+1,-1)
    work = [(0,0)]
    for row in range(2):
        for t in range(length):
            ch = pt[row,t]
            q = t*n+ct[row,t]
            if letters[q] >= 0 and letters[q] != ch:
                return False
            letters[q] = ch
            if prev[ch] >= 0:
                work.append((q,prev[ch]))
            prev[ch] = q
    while work:
        x,y = work.pop()
        x,y = find(par,x),find(par,y)
        if x == y:
            continue
        if letters[x]>=0 and letters[y]>=0 and letters[x]!=letters[y]:
            return False
        u=x
        while u>=0:
            t=u//n
            v=y
            while v>=0:
                s=v//n
                if s==t:
                    return False
                if max(t,s)+1<length and classes[t]==classes[s]:
                    work.append((u+n,v+n))
                if min(t,s)>0 and classes[t-1]==classes[s-1]:
                    work.append((u-n,v-n))
                v=nxt[v]
            u=nxt[u]
        par[y]=x
        nxt[end[x]]=y
        end[x]=end[y]
        letters[x]=max(letters[x],letters[y])
    return True


def test(words, ciphertext):
    chars=sorted(set(''.join(words)))
    ids={c:i for i,c in enumerate(chars)}
    pt=np.array([[ids[c] for c in w] for w in words])
    cards=sorted(set(sum(ciphertext,[])))
    ct=np.array([[cards.index(c) for c in row] for row in ciphertext])
    parts=list(range(len(chars)))
    for a,b in zip(*pt):
        old,new=parts[b],parts[a]
        parts=[new if x==old else x for x in parts]
    counts=Counter(parts[i] for i in pt[0])
    order=list(counts)
    # Choose the most frequent group first to fix the binary name symmetry.
    order.sort(key=lambda x:-counts[x])
    labels=np.array([order.index(parts[i]) for i in pt[0]])
    def check(v):
        return bool(allowed(pt,ct,np.array(v)[labels],len(cards)))
    free=check(range(len(order)))
    assert free==closure(words,ciphertext)
    if not free:
        return 'free fails'
    if check([0]*len(order)):
        return 'one passes'
    def visit(assign):
        if len(assign)==len(order):
            return True
        for bit in (0,1):
            v=assign+[bit]
            # Each unassigned component retains its own independent permutation.
            relaxed=v+list(range(2,2+len(order)-len(v)))
            if check(relaxed) and visit(v):
                return True
        return False
    return 'two passes' if visit([0]) else 'two excluded'


def main():
    corpus=HERE.parent/'data/corpus.json'
    prior=HERE/'stutter_source_closure.json'
    paths={k:HERE/'english_grimm_source'/('en_'+k+'.txt') for k in ('letters','space')}
    sources={k:p.read_text().strip() for k,p in paths.items()}
    ct=[json.loads(corpus.read_bytes())['full'][k][25:50] for k in ('E1','W1')]
    rows=[]
    for rec in json.loads(prior.read_bytes())['records']:
        if rec['source']!='grimm':
            continue
        txt=sources[rec['profile']]
        for pair in rec['pairs']:
            _,i,_,j=pair['source_positions']
            words=[txt[i:i+25],txt[j:j+25]]
            for flip,ok in enumerate(pair['orientations']):
                if ok:
                    result=test(words[::-1] if flip else words,ct)
                    assert result!='free fails'
                    rows.append([rec['profile'],i,j,flip,result])
    plants=[]
    for seed in range(172800,172824):
        rng=random.Random(seed)
        txt=sources['space']
        chars=sorted(set(txt))
        start=rng.randrange(len(txt)-24)
        w=txt[start:start+25]
        groups=[i%3 for i in range(len(chars))]
        rng.shuffle(groups)
        group=dict(zip(chars,groups))
        v=list(w)
        for t in DIFF:
            v[t]=rng.choice([x for x in chars if x!=v[t] and group[x]==group[v[t]]])
        words=[w,''.join(v)]
        deck=rng.sample(range(83),83)
        moves=[rng.sample(range(83),83) for _ in range(3)]
        key=hashlib.sha256(json.dumps([deck,moves,groups]).encode()).hexdigest()
        out=[[],[]]
        for a,b in zip(*words):
            for row,ch in zip(out,(a,b)):
                row.append(deck[chars.index(ch)])
            deck=[deck[i] for i in moves[group[a]]]
        planted_pt=np.array([[chars.index(ch) for ch in word] for word in words])
        assert allowed(planted_pt,np.array(out),np.array([group[ch] for ch in w]),83)
        good=test(words,out)
        assert good!='free fails'
        order=list(range(25))
        for lo,hi in ((0,4),(4,8),(8,12),(12,25)):
            order[lo:hi]=order[lo:hi][::-1]
        control=test([''.join(w[i] for i in order) for w in words],out)
        plants.append([seed,start,key,good,control])
    files=[*paths.values(),corpus,prior,Path(__file__),HERE/'stutter_source_closure.py',HERE/'allomorph_transcribing.py']
    result=dict(target=rows,plants=plants,coords='raw [25,50), E1 then W1; prior survivors only, retrospective',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
    print(Counter(r[-1] for r in rows),Counter(r[-2] for r in plants),Counter(r[-1] for r in plants))


if __name__=='__main__':
    main()

