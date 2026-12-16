from pathlib import Path
import numpy as np, json
from hashlib import sha256
from numba import njit,prange,set_num_threads
from collections import defaultdict, Counter
P=Path(__file__)
src=P.parent.parent/'data/corpus.json'
data=json.loads(src.read_bytes())['full']
names=list(data)
start=np.cumsum([0]+[len(v) for v in data.values()])
x=np.array(sum(data.values(),[]),dtype=np.int16)
links=[('E2',39,'E2',74,32),('E4',68,'W4',71,34),('W1',29,'E2',34,28),('W1',33,'W1',63,33),('W1',60,'E2',70,27),
('E4',68,'E5',69,30),('W4',36,'E5',35,31),('E4',57,'E5',58,33),
('E1',29,'W1',29,4),('E1',37,'W1',37,13),('E1',68,'W1',70,9)]
for j,k in enumerate(names):
    for l in names[:j]:
        i=1
        while data[k][i]==data[l][i]:i+=1
        links.append((k,1,l,1,i-1))
def loc(k,t):return int(start[names.index(k)]+t)
def chunks(strict):
    groups=np.arange(len(x))
    cuts=set(start)|set(start[:-1]+1)
    if strict:
        for a,i,b,j,n in links:
            u,v=loc(a,i),loc(b,j)
            cuts.update((u,v,u+n,v+n))
            for h in range(n):
                groups[groups==groups[u+h]]=groups[v+h]
    buckets=defaultdict(list)
    for i,c in enumerate(groups):buckets[c].append(i)
    out=[]
    for cells in sorted(buckets.values()):
        if out and not cuts.intersection(cells) and [i+out[-1][1] for i in out[-1][0]]==cells:out[-1][1]+=1
        else:out.append([cells,1])
    return out
def prepare(strict):
    groups=chunks(strict)
    # Choose a random cell (length-weighted segment), reverse a random interval in every aligned copy.
    opts=[];tickets=[]
    for cells,length in groups:
        if length<2:continue
        tickets.extend([len(opts)]*(length*len(cells)))
        opts.append([length,len(cells)]+cells)
    arr=np.full((len(opts),max(map(len,opts))),-1,dtype=np.int32)
    for i,v in enumerate(opts):arr[i,:len(v)]=v
    return arr,np.array(tickets),groups
@njit
def chain(initial,options,tickets,steps,seed,owner,cap):
    np.random.seed(seed)
    y=initial.copy()
    delta=np.zeros((9,cap+1),dtype=np.int32)
    changed=np.zeros(len(y),dtype=np.int32)
    touched=np.empty(len(y),dtype=np.int32)
    for it in range(1,steps+1):
        row=options[tickets[np.random.randint(len(tickets))]]
        a=np.random.randint(row[0]);b=np.random.randint(row[0]-1)
        if b>=a:b+=1
        if a>b:a,b=b,a
        size=0
        for u in range(2,2+row[1]):
            base=row[u]
            for i in range(base+a,base+b+1):
                changed[i]=it;touched[size]=i;size+=1
        # Internal pairs in a reversed interval retain their separation.
        delta[:,:]=0
        for sign in (-1,1):
            if sign==1:
                for u in range(2,2+row[1]):
                    base=row[u]
                    for i in range((b-a+1)//2):
                        v=base+a+i;w=base+b-i;y[v],y[w]=y[w],y[v]
            for j in range(size):
                v=touched[j];k=owner[v]
                off=j%(b-a+1)
                for d in range(1,cap+1):
                    if d>off and v>=d and owner[v-d]==k and y[v-d]==y[v]:delta[k,d]+=sign
                    if d>b-a-off and v+d<len(y) and changed[v+d]!=it and owner[v+d]==k and y[v+d]==y[v]:delta[k,d]+=sign
        if delta.any():
            for u in range(2,2+row[1]):
                base=row[u]
                for i in range((b-a+1)//2):
                    v=base+a+i;w=base+b-i;y[v],y[w]=y[w],y[v]
    return y
@njit(parallel=True)
def fork(initial,options,tickets,steps,seed,owner,n,cap):
    out=np.empty((n,len(initial)),dtype=np.int16)
    for j in prange(n):
        out[j]=chain(initial,options,tickets,steps,seed+j,owner,cap)
    return out
def audit(z,strict,cap):
    y=np.vstack([x,z])
    minimum=np.full((len(y),19),200)
    movable=0;events=0
    partitions=np.full((3,len(y),19),200)
    for i,k in enumerate(names):
        r=y[:,start[i]:start[i+1]]
        assert (r[:,0]==r[0,0]).all() and (np.sort(r,axis=1)==np.sort(r[0])).all()
        for d in range(1,21):
            match=r[:,d:]==r[:,:-d]
            if d<=cap:assert (match.sum(1)==match[0].sum()).all()
            if d<=8:
                assert (match.sum(1)==match[0].sum()).all()
                events+=int(match[0].sum())
                movable+=int((match[0]&~match.all(0)).sum())
            if d==1:continue
            u,t=np.nonzero(match);same=np.diff(u)==0
            np.minimum.at(partitions[i//3,:,d-2],u[1:][same],np.diff(t)[same])
            np.minimum.at(minimum[:,d-2],u[1:][same],np.diff(t)[same])
    if strict:
        for a,i,b,j,n in links:
            c=loc(a,i);d=loc(b,j)
            pairs=y[:,c:c+n]*83+y[:,d:d+n]
            assert (np.sort(pairs,axis=1)==np.sort(pairs[0])).all()
    assert events==86 and minimum[0,:7].min()==12
    prefix=np.minimum.accumulate(minimum,axis=1)
    ranks=np.array([np.bincount(col,minlength=201)[::-1].cumsum()[::-1][col] for col in prefix.T]).T
    best=ranks.min(1)
    def stats(mm):
        z=np.minimum.accumulate(mm,axis=1)
        rank=np.array([np.bincount(col,minlength=201)[::-1].cumsum()[::-1][col] for col in z.T]).T
        return [int(z[0,6]),int((z[:,6]>=12).sum()),int((rank.min(1)<=rank[0].min()).sum()),int(z[0,7])]
    sub=[stats(mm) for mm in partitions]
    without=[stats(np.delete(partitions,j,axis=0).min(axis=0)) for j in range(3)]
    assert np.array_equal(partitions.min(0),minimum)
    return dict(three_groups=sub,leave_out=without,movable=movable,events=events,mean_cells_changed=float((z!=x).sum(1).mean()),tail8=int(ranks[0,6]),bestlag=int(ranks[0].argmin()+2),scan=int((best<=best[0]).sum()),denominator=len(y),raw=ranks[0].tolist(),batch_hash=sha256(z.tobytes()).hexdigest())
def main():
    set_num_threads(6)
    owner=np.repeat(np.arange(9),np.diff(start))
    results=[]
    strict=True
    for cap in (8,12,20):
        options,tickets,groups=prepare(strict)
        seed=211000+cap*10000
        steps=8192
        parent=chain(x,options,tickets,steps,seed,owner,cap)
        z=fork(parent,options,tickets,steps,seed+1,owner,4095,cap)
        r=audit(z,strict,cap)
        print(cap,r,flush=True)
        results.append(dict(cap=cap,strict=strict,groups=groups,seed=seed,steps=steps,report=r))
    P.with_suffix('.json').write_text(json.dumps(dict(results=results,coordinates='raw zero-based header-inclusive. Group offsets in concatenated panels.',order=names,group_fields=['observed min through 8','count min>=12 through 8','scan count','observed min through 9'],links=links,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (P,src)}),indent=1))
if __name__=='__main__':main()
