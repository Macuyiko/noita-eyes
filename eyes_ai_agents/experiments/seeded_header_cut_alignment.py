"""Common root with free cyclic panel cuts, ordinary seeded header moves and shared openings."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from seeded_three_class_stride import START,setup,geometry

HERE=Path(__file__).resolve().parent


@njit
def choose(i,allowed,cuts,headers,initial,tags,arr,used,best):
    if i==len(headers):
        n=0
        for k in range(3):
            distinct=True
            for j in range(k):
                if used[j] and cuts[j]==cuts[k]:distinct=False
            if used[k] and distinct:n+=1
        return n if n>best else 0
    for k in range(3):
        if not allowed[i,k]:continue
        h=(initial[headers[i]]+cuts[k])%83
        if tags[h]>=0 and tags[h]!=k:continue
        old=tags[h];tags[h]=k;used[k]+=1;arr[i]=k
        val=choose(i+1,allowed,cuts,headers,initial,tags,arr,used,best)
        used[k]-=1;tags[h]=old
        if val:return val
    return 0


@njit
def solve(initial,moves,headers,groups,labelsA,labelsB,labelsC,tie):
    best=0;witness=np.zeros(13,np.int64);mixed=np.zeros(3,np.int64)
    inverse=np.empty((3,83),np.int64)
    for k in range(3):inverse[k]=np.argsort(moves[k])
    for x in range(83):
        cuts=(inverse[:,x]-initial[66])%83
        # The three inverse positions above locate the header's source for output head x.
        pos=np.empty((3,83),np.int64)
        for k in range(3):
            for c in range(83):pos[k,c]=moves[k,(initial[c]+cuts[k])%83]
        ab=np.ones((3,3,3),np.bool_)
        for k in range(3):
            for l in range(3):
                for c in labelsA:
                    if pos[k,c]!=pos[l,c]:ab[0,k,l]=False
                for c in labelsB:
                    if pos[k,c]!=pos[l,c]:ab[1,k,l]=False
                for c in labelsC:
                    if pos[k,c]!=pos[l,c]:ab[2,k,l]=False
                if k<l:
                    for g in range(3):mixed[g]+=int(ab[g,k,l] and cuts[k]!=cuts[l])
        for a in range(3):
            for b in range(3):
                if tie==2 and pos[a,5]!=pos[b,5]:continue
                for e in range(3):
                    if not ab[1,b,e]:continue
                    allowed=np.empty((len(headers),3),np.bool_)
                    for i,g in enumerate(groups):
                        for k in range(3):
                            if g==0:allowed[i,k]=ab[0,a,k]
                            elif g==1:allowed[i,k]=ab[1,b,k]
                            else:allowed[i,k]=ab[1,b,k] and ab[2,e,k]
                    possible=np.zeros(83,np.bool_)
                    for k in range(3):
                        if allowed[:,k].any():possible[cuts[k]]=True
                    while possible.sum()>best:
                        arr=np.zeros(len(headers),np.int64)
                        n=choose(0,allowed,cuts,headers,initial,np.full(83,-1),arr,np.zeros(3,np.int64),best)
                        if not n:break
                        best=n;witness[0]=x;witness[1:4]=cuts;witness[4:]=arr
    return best,witness,mixed


def replay(rows,root,moves,w,tie):
    x=w[0];cuts=w[1:4];ks=w[4:];assign={};decks=[]
    for row,k in zip(rows,ks):
        deck=np.roll(root,cuts[k]);h=deck.tolist().index(row[0])
        assert assign.setdefault(h,k)==k
        decks.append(deck[np.argsort(moves[k])])
    groups=[[0,1,2],[3,4,5,6,7,8],[6,7,8]]
    words=[[] for row in rows]
    stops=[24,24,24,5,5,5,20,20,20]
    for t in range(1,25):
        for i,row in enumerate(rows):
            if stops[i]<t:continue
            h=decks[i].tolist().index(row[t]);words[i].append(h)
            if h not in assign:
                assign[h]=next(k for k,cap in enumerate((25,25,10)) if list(assign.values()).count(k)<cap)
            decks[i]=decks[i][np.argsort(moves[assign[h]])]
    for g,depth in zip(groups,[24,5,20]):assert all(words[i][:depth]==words[g[0]][:depth] for i in g)
    assert all(w[:tie]==words[0][:tie] for w in words)
    return len(assign)


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];rows=[data[n] for n in names]
    headers=np.array([r[0] for r in rows]);groups=np.array([0]*3+[1]*3+[2]*3)
    labels=[np.array(sorted(set(rows[i][1:end]))) for i,end in [(0,25),(3,6),(6,21)]]
    control_root=np.arange(83)
    control_moves=np.array([(control_root+k)%83 for k in range(3)])
    for tie in (1,2):
        n,w,_=solve(control_root,control_moves,headers,groups,*labels,tie)
        assert n==3
        replay(rows,control_root,control_moves,w,tie)
    records=[]
    for seed in range(START,START+4096):
        moves,roots=geometry(setup(seed),0);root=roots[0]
        res=[]
        for tie in (1,2):
            best,w,mixed=solve(np.argsort(root),moves,headers,groups,*labels,tie)
            assert best>=1
            replay(rows,root,moves,w,tie)
            res.append(dict(maximum=int(best),witness=w.tolist(),mixed=mixed.tolist()))
        records.append([seed,res])
    files=[source,Path(__file__),HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,coords='raw1:25 triple A, raw1:6 six B, raw1:21 E4/W4/E5; shared first 1 or 2 across nine; raw0 ordinary header; preexposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),separators=(',',':')))
    from collections import Counter
    print([Counter(r[t]['maximum'] for s,r in records) for t in (0,1)])
    print(np.sum([r[0]['mixed'] for s,r in records],axis=0))


if __name__=='__main__':main()
