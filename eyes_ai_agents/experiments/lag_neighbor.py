from branch_phase import *
import random
def screen(rows,S,K=37):
    N=83;allset=set(range(N));dom=[allset.copy()for _ in range(N)]
    # enumerate minimal first-read witnesses in virtual slots
    demands=defaultdict(list)
    for k,r in rows.items():
        first={};prev=[]
        for i,c in enumerate(r):
            prev.append([s for s in range(1,i) if r[s]==c])
            first.setdefault(c,i)
        masks=[{i for i in range(len(r))if (v+i*S)%N<K}for v in range(N)]
        for x in range(N):
            # if x cannot be read at first c, x+S must be read by i-2.
            # Earliest read of v either reads initial label or one deposited by previous read of v+S.
            for c,t in first.items():
                if t in masks[x]:continue
                lim=t-2;v=(x+S)%N
                clause=[]
                while lim>=0:
                    labels=set();bound=-1
                    for i in masks[v]:
                        if i<=lim:
                            labels.add(r[i])
                            for s in prev[i]:
                                if s in masks[v]:bound=max(bound,s-1)
                    if labels:clause.append((v,labels))
                    v=(v+S)%N;lim=bound
                if clause:demands[x,c].append(clause)
                else:dom[x].discard(c)
    while True:
        before=sum(map(len,dom))
        pred=[{}for _ in range(N)]
        for x in range(N):
            for c in sorted(dom[x]):
                need=allset.copy()
                for clause in demands[x,c]:
                    if not any((dom[v]&l)-{c} for v,l in clause[1:]):need&=clause[0][1]
                pred[x][c]=(need-{c})&dom[(x+S)%N]
                if not pred[x][c]:dom[x].remove(c)
            if not dom[x]:return None
            dom[(x+S)%N]&=set().union(*pred[x].values())
        for c in range(N):
            loc=[x for x in range(N)if c in dom[x]]
            if not loc:return None
            if len(loc)==1:dom[loc[0]]={c}
        if before==sum(map(len,dom)):return dom
def plant(rows,S,K,seed):
    rng=random.Random(seed);d=list(range(83));rng.shuffle(d);out={}
    for k,r in rows.items():
        deck=d[:];last=None;out[k]=[]
        for _ in r:
            h=rng.randrange(K);out[k].append(deck[h])
            if last!=None:deck[h],deck[last]=deck[last],deck[h]
            deck=deck[-S:]+deck[:-S];last=h
    return d,out
if __name__=='__main__':
    rows={k:v[1:]for k,v in D.items()}
    for S in range(37,42):
        d,r=plant(rows,S,37,S)
        dom=screen(r,S)
        assert dom and all(c in dom[x]for x,c in enumerate(d))
        dom=screen(rows,S)
        print(S,dom and sum(map(len,dom)))
