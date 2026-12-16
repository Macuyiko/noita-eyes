"""Strengthen cycle capacities by testing whether any n labels fit a shared k-slot set."""
from pathlib import Path
import json
from hashlib import sha256
import numpy as np
from numba import njit
from permutation_untied_capacity import options

@njit
def pop(x):
    count=0
    while x:
        x=x&(x-np.uint64(1))
        count+=1
    return count

@njit
def search(a,i,need,lo,hi,k,nodes,limit):
    if need==0:return 1
    nodes[0]+=1
    if nodes[0]>limit:return -1
    # Ignore label collisions entirely. A label whose mask is already covered
    # can always be included under this relaxation.
    budget=k-pop(lo)-pop(hi)
    available=0
    first=-1
    for j in range(i,len(a)):
        if len(a)-j+available<need:return 0
        for z in a[j]:
            if pop(z[0]&~lo)+pop(z[1]&~hi)<=budget:
                available+=1
                if first<0:first=j
                break
    if available<need:return 0
    if budget==0:return 1
    for z in a[first]:
        l=lo|z[0];h=hi|z[1]
        if pop(l)+pop(h)>k:continue
        status=search(a,first+1,need-1,l,h,k,nodes,limit)
        if status:return status
        if l==lo and h==hi:return 0
        if lo==0 and hi==0:break
    if available==need:return 0
    return search(a,first+1,need,lo,hi,k,nodes,limit)

def trial(ts,n,k,limit):
    masks=sorted(options(ts,n),key=lambda a:-a[0].bit_count())
    a=np.array([[(v&((1<<64)-1),v>>64) for v in group] for group in masks],dtype=np.uint64)
    nodes=np.zeros(1,np.int64)
    zero=np.uint64(0)
    return int(search(a,0,n,zero,zero,k,nodes,limit)),int(nodes[0])

def main():
    p=Path(__file__);prior=p.with_name('permutation_untied_capacity.json')
    corpus=p.parent.parent/'data/corpus.json'
    data=json.loads(corpus.read_bytes())['full']
    ts=[{i for r in data.values() for i,c in enumerate(r[1:]) if c==x} for x in range(83)]
    costs=json.loads(prior.read_bytes())['costs']
    best=[0]+[1000]*83;out={}
    for n in range(1,84):
        # If no cycle of this length can reach the global ratio, all partitions
        # using exclusively such expensive lengths are excluded.
        k=37*n//83
        if n>41:k=37-best[83-n]
        if n<=41:
            for test_cap in range(max(k,costs[n]),n):
                state,_=trial(ts,n,test_cap,60000)
                if state:break
                costs[n]=test_cap+1
        status,nodes=(0,0) if costs[n]>k else trial(ts,n,k,1500000)
        if status==0:costs[n]=max(costs[n],k+1)
        for j in range(n,84):best[j]=min(best[j],costs[n]+best[j-n])
        out[n]=[k,status,nodes]
        if status or n%10==0:print(n,k,status,nodes,flush=True)
    print('lower',best[83],flush=True)
    p.with_suffix('.json').write_text(json.dumps(dict(results=out,costs=costs,best=best,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,corpus,prior,p.with_name('permutation_untied_capacity.py'))}),indent=1))

if __name__=='__main__':main()

