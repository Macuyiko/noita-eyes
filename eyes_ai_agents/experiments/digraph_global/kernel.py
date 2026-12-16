import math
import numpy as np
from numba import njit
from experiments.digraph_heatbath.gibbs import gram,conditional

@njit
def global_delta(key,a,b,charcounts,grams,quad,mono):
    size=mono.shape[0];delta=mono[a,charcounts[b]]+mono[b,charcounts[a]]-mono[a,charcounts[a]]-mono[b,charcounts[b]]
    for g in grams:
        old=0;new=0
        for endpoint in g:
            c=key[endpoint];old=old*size+c;new=new*size+(b if c==a else a if c==b else c)
        delta+=quad[new]-quad[old]
    return delta

@njit
def run(grams,counts,affected,sizes,quad,mono,weights,seed):
    np.random.seed(seed);size=mono.shape[0];key=np.zeros(166,np.int64);owners=np.full(size*size,-1,np.int64);cumulative=np.cumsum(weights)
    for label in range(83):
        while True:
            pair=min(np.searchsorted(cumulative,np.random.random()),size*size-1)
            if owners[pair]<0:break
        key[2*label]=pair//size;key[2*label+1]=pair%size;owners[pair]=label
    charcounts=np.zeros(size,np.int64)
    for i in range(166):charcounts[key[i]]+=counts[i]
    total=0.
    for g in grams:total+=gram(key,g,quad,size)
    for c in range(size):total+=mono[c,charcounts[c]]
    best=total;bestkey=key.copy();deltas=np.empty(size*size);probabilities=np.empty(size*size);evaluated=0;changed=0;global_changed=0
    pairs=np.array([(a,b) for a in range(size) for b in range(a+1,size)],np.int64)
    keys=np.empty((32,166),np.int64);scores=np.empty(32)
    for sweep in range(16):
        order=np.random.permutation(83)
        for j in range(83):
            label=order[j];old0=key[2*label];old1=key[2*label+1];oldpair=old0*size+old1;mass=counts[2*label];evaluated+=conditional(key,label,owners,mass,charcounts,grams,affected[label],sizes[label],quad,mono,deltas)
            step=sweep*83+j;temperature=15.*math.exp(math.log(.5/15.)*step/1327.);peak=np.max(deltas)
            for pair in range(size*size):probabilities[pair]=math.exp((deltas[pair]-peak)/temperature)
            target=np.random.random()*np.sum(probabilities);acc=0.;selected=oldpair
            for pair in range(size*size):
                acc+=probabilities[pair]
                if acc>target:selected=pair;break
            a=selected//size;b=selected%size
            if selected!=oldpair:
                changed+=1;owners[oldpair]=-1;owners[selected]=label;charcounts[old0]-=mass;charcounts[old1]-=mass;charcounts[a]+=mass;charcounts[b]+=mass;key[2*label]=a;key[2*label+1]=b
            total+=deltas[selected]
            if total>best:best=total;bestkey=key.copy()
        keys[2*sweep]=key;scores[2*sweep]=total
        for index in np.random.permutation(len(pairs)):
            a=pairs[index,0];b=pairs[index,1];delta=global_delta(key,a,b,charcounts,grams,quad,mono)
            if delta>=0 or np.random.random()<math.exp(delta/temperature):
                global_changed+=1
                for endpoint in range(166):
                    c=key[endpoint];key[endpoint]=b if c==a else a if c==b else c
                temp=charcounts[a];charcounts[a]=charcounts[b];charcounts[b]=temp;owners[:]=-1
                for label in range(83):owners[key[2*label]*size+key[2*label+1]]=label
                total+=delta
                if total>best:best=total;bestkey=key.copy()
        keys[2*sweep+1]=key;scores[2*sweep+1]=total
    return best,bestkey,total,key,changed,evaluated,global_changed,keys,scores
