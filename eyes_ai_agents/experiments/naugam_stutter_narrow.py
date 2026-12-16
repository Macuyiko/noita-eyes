"""Search directly for a narrow read window with the minimum six substitutions."""
import hashlib,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from numba import njit
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
ct=np.array([rows[n][:50] for n in ('E1','W1')])
@njit(nogil=True)
def assess(order,ct,d,s,k):
    a=np.empty(50,np.int64)
    invalid=0;prefix=0;different=0
    for branch in range(2):
        deck=order.copy()
        pos=np.empty(83,np.int64)
        for i in range(83):pos[deck[i]]=i
        for j,c in enumerate(ct[branch]):
            i=pos[c];dest=(i+d)%83
            invalid+=int((i+s*j)%83>=k)
            if branch==0:a[j]=i
            elif i!=a[j]:
                prefix+=int(0<j<25)
                different+=int(j>=25)
            other=deck[dest]
            deck[i]=other;deck[dest]=c;pos[other]=i;pos[c]=dest
    return invalid,prefix,different
@njit(nogil=True)
def walk(ct,d,s,k,seed):
    np.random.seed(seed)
    order=np.random.permutation(83);record=order.copy();best=999;score=999
    for it in range(350000):
        if it%12000==0 and it and best<999:
            order=record.copy();score=best
        i=np.random.randint(83);j=np.random.randint(83)
        order[i],order[j]=order[j],order[i]
        out,prefix,diff=assess(order,ct,d,s,k)
        val=out+prefix*4+max(0,diff-6)*3
        if val<best:
            best=val;record=order.copy()
            if val==0:break
        temp=.1+.75*(1-(it%4000)/4000)**2
        if val<=score or np.random.random()<np.exp((score-val)/temp):score=val
        else:order[i],order[j]=order[j],order[i]
    return best,record
def trial(job):
    d,s,k,seed=job
    score,order=walk(ct,d,s,k,seed)
    deck0=order.tolist();words=[]
    for row in ct:
        deck=deck0.copy();word=[]
        for c in row:
            i=deck.index(c);j=(i+d)%83
            word.append(i);deck[i],deck[j]=deck[j],deck[i]
            deck=deck[-s:]+deck[:-s]
        words.append(word)
    return dict(D=d,S=s,K=k,seed=seed,score=score,root=deck0,words=words,
        out=sum(i>=k for w in words for i in w),diff=[j for j,(u,v) in enumerate(zip(*words)) if u!=v])
jobs=[(d,s,37,1446100+100*i+j) for i,(d,s) in enumerate([(33,8),(8,35),(30,11),(12,29)]) for j in range(4)]
with ThreadPoolExecutor(max_workers=8) as ex:results=list(ex.map(trial,jobs))
print([(r['D'],r['out'],r['diff']) for r in results if r['score']==0],min(r['score'] for r in results))
(here/'naugam_stutter_narrow.json').write_text(json.dumps(dict(results=results,coords='raw0 [0:50), heuristic width37 construction, every saved key decoded independently',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))

