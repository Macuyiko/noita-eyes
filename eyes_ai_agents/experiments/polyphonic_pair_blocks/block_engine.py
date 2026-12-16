import numpy as np
from numba import njit
from experiments.polyphonic_viterbi.engine import decode

@njit
def sweep(raw,starts,key,quad,mono,size,seed):
    np.random.seed(seed);key=key.copy();order=np.random.permutation(83)
    score,_,_=decode(raw,starts,key,quad,size,mono)
    chosen=np.zeros((83,2),dtype=np.int64);scores=np.zeros(83);counts=np.zeros(83,dtype=np.int64)
    for k in range(83):
        c=order[k];bestscore=score;a0=key[2*c];b0=key[2*c+1];besta=a0;bestb=b0
        for a in range(size):
            for b in range(size):
                key[2*c]=a;key[2*c+1]=b
                trial,_,_=decode(raw,starts,key,quad,size,mono);counts[k]+=1
                if trial>bestscore:bestscore=trial;besta=a;bestb=b
        key[2*c]=besta;key[2*c+1]=bestb;score=bestscore
        chosen[k,0]=besta;chosen[k,1]=bestb;scores[k]=score
    return key,score,order,chosen,scores,counts
