import numpy as np
from numba import njit
from experiments.orientation_fivegram.kernel import setup,gram_value

@njit
def group(key,variables,a,b,grams,counts,affected,sizes,table,entropy):
    original=key.copy();letters,cache,total,h=setup(key,grams,counts,table,entropy)
    fixed=h-entropy[letters[a]]-entropy[letters[b]];ca=letters[a];cb=letters[b]
    scores=np.empty(1<<len(variables));scores[0]=total/len(grams)*h
    best=scores[0];maskbest=0;previous=0
    for step in range(1,1<<len(variables)):
        mask=step^(step>>1);difference=mask^previous;bit=0
        while (difference>>bit)!=1:bit+=1
        v=variables[bit];old=key[v];new=b if old==a else a;key[v]=new
        if old==a:ca-=counts[v];cb+=counts[v]
        else:cb-=counts[v];ca+=counts[v]
        for j in range(sizes[v]):
            i=affected[v,j];value=gram_value(key,grams[i],table);total+=value-cache[i];cache[i]=value
        value=total/len(grams)*(fixed+entropy[ca]+entropy[cb]);scores[mask]=value
        if value>best+1e-10:best=value;maskbest=mask
        previous=mask
    key=original.copy()
    for bit in range(len(variables)):
        if (maskbest>>bit)&1:
            v=variables[bit];key[v]=b if key[v]==a else a
    return best,key,maskbest,scores

@njit
def run(initial,grams,counts,affected,sizes,table,entropy,seed):
    np.random.seed(seed);key=initial.copy();pairs=np.empty((351,2),np.int64);at=0
    for a in range(27):
        for b in range(a+1,27):pairs[at,0]=a;pairs[at,1]=b;at+=1
    # Highest mass first, then lower type index; stable selection independent of np sort ties.
    order=np.empty(166,np.int64);used=np.zeros(166,np.bool_)
    for i in range(166):
        selected=-1
        for v in range(166):
            if not used[v] and (selected<0 or counts[v]>counts[selected]):selected=v
        order[i]=selected;used[selected]=True
    traces=np.empty((4,166),np.int64);scores=np.empty(4);evaluations=np.zeros(4,np.int64);changed=np.zeros(4,np.int64)
    for sweep in range(4):
        for j in np.random.permutation(351):
            a,b=pairs[j];variables=np.empty(12,np.int64);m=0
            for v in order:
                if key[v]==a or key[v]==b:
                    variables[m]=v;m+=1
                    if m==12:break
            before=key.copy();score,key,mask,_=group(key,variables[:m],a,b,grams,counts,affected,sizes,table,entropy)
            evaluations[sweep]+=1<<m
            if np.any(key!=before):changed[sweep]+=1
        traces[sweep]=key;scores[sweep]=score
    return key,traces,scores,evaluations,changed
