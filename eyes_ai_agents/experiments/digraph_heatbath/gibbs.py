import math
import numpy as np
from numba import njit
@njit
def gram(key,g,quad,size):return quad[((key[g[0]]*size+key[g[1]])*size+key[g[2]])*size+key[g[3]]]
@njit
def conditional(key,label,owners,mass,charcounts,grams,affected,length,quad,mono,deltas):
    size=mono.shape[0];old0=key[2*label];old1=key[2*label+1];oldscore=0.
    for k in range(length):oldscore+=gram(key,grams[affected[k]],quad,size)
    evaluated=0
    for pair in range(size*size):
        if owners[pair]>=0 and owners[pair]!=label:deltas[pair]=-np.inf;continue
        a=pair//size;b=pair%size;key[2*label]=a;key[2*label+1]=b;delta=-oldscore
        for k in range(length):delta+=gram(key,grams[affected[k]],quad,size)
        chars=np.array([old0,old1,a,b])
        for i in range(4):
            c=chars[i];seen=False
            for j in range(i):
                if chars[j]==c:seen=True
            if seen:continue
            dc=mass*((1 if a==c else 0)+(1 if b==c else 0)-(1 if old0==c else 0)-(1 if old1==c else 0))
            delta+=mono[c,charcounts[c]+dc]-mono[c,charcounts[c]]
        deltas[pair]=delta;evaluated+=1
    key[2*label]=old0;key[2*label+1]=old1;return evaluated
@njit
def run(grams,counts,affected,sizes,quad,mono,weights,sweeps,seed):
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
    best=total;bestkey=key.copy();deltas=np.empty(size*size);probabilities=np.empty(size*size);evaluated=0;changed=0;keys=np.empty((sweeps,166),np.int64);scores=np.empty(sweeps)
    for sweep in range(sweeps):
        order=np.random.permutation(83)
        for j in range(83):
            label=order[j];old0=key[2*label];old1=key[2*label+1];oldpair=old0*size+old1;mass=counts[2*label];evaluated+=conditional(key,label,owners,mass,charcounts,grams,affected[label],sizes[label],quad,mono,deltas)
            step=sweep*83+j;temperature=15.*math.exp(math.log(.5/15.)*step/max(sweeps*83-1,1));peak=np.max(deltas)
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
        keys[sweep]=key;scores[sweep]=total
    return best,bestkey,total,key,changed,evaluated,keys,scores
