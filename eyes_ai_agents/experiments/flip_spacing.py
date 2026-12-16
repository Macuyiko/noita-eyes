"""Separator reversal versus a fixed shuffled update, paired templates and heads."""
from flip_cuts import *
import numpy as np
P=Path(__file__)
panels=list(data)
lengths=list(map(len,data.values()))
N=sum(lengths)
ts=np.concatenate([np.arange(n) for n in lengths])
starts=np.r_[0,np.cumsum(lengths)[:-1]]
def score(x):
    y=(x[:,4:]==x[:,:-4])&(ts[4:]>=4)
    r,t=np.nonzero(y)
    dist=np.full(len(x),200,dtype=int)
    keep=(np.diff(r)==0)&(np.diff(ts[t+4])>0)&(np.diff(t)==np.diff(ts[t+4]))
    np.minimum.at(dist,r[1:][keep],np.diff(t)[keep])
    return np.stack([y.sum(1),dist],axis=1)
def groups(interior):
    ids=np.arange(N)
    def ix(k,t):return starts[panels.index(k)]+t
    def merge(a,b):
        ids[ids==ids[b]]=ids[a]
    for j,k in enumerate(panels):
        for l in panels[:j]:
            for t in range(1,min(len(data[k]),len(data[l]))):
                if data[k][t]!=data[l][t]:break
                merge(ix(k,t),ix(l,t))
    # Preserve the shared E1/W1 post-edit islands and E4/E5 literal stutter.
    for a,b,i,j in [('E1','W1',29,50),('E4','E5',21,43)]:
        for t in range(i,j):
            if data[a][t]==data[b][t]:merge(ix(a,t),ix(b,t))
    if interior:
        w,o=setup(data);count=0
        for (k,t),(a,b) in (w|o).items():
            offsets=[u for n,u in w if n==k]
            if min(offsets)<=t<=max(offsets):merge(ix(*a),ix(*b));count+=1
        assert count==123
    return np.unique(ids,return_inverse=True)[1].reshape(-1)
def sample(rng,m,k,p,interior):
    ids=groups(interior)
    cols=int(ids.max()+1)
    # Independent tentative separators, suppress adjacent choices by random priority.
    pr=rng.random((m,cols));pr[:,ids[starts]]=1
    for a,b,i,j in [('E1','W1',25,50),('E4','E5',21,43)]:
        for t in range(i,j):
            if data[a][t]!=data[b][t]:
                for k0 in (a,b):pr[:,ids[starts[panels.index(k0)]+t]]=1
    chosen=pr<p
    for i in np.flatnonzero(ts):
        a,b=ids[i-1:i+1]
        assert a!=b
        live=chosen[:,a]&chosen[:,b]
        chosen[live&(pr[:,a]>pr[:,b]),a]=False
        chosen[live&(pr[:,a]<=pr[:,b]),b]=False
    heads=np.empty((m,k),dtype=int);heads[:,0]=0
    axes=[];shuffles=[]
    for j in range(m):
        h=np.sort(rng.choice(83-k,k-1,replace=False))+np.arange(k-1)+2
        heads[j,1:]=rng.permutation(h)
        outside=np.setdiff1d(np.arange(83),heads[j])
        axis=rng.choice(outside);axes.append(axis)
        perm=rng.permutation(83)
        u=np.where(perm==0)[0][0]
        perm[u],perm[axis]=perm[axis],perm[u]
        shuffles.append(perm)
        assert not set(h-1)&set(heads[j]) and perm[axis]==0
    axis=np.array(axes)
    idx=np.arange(m)
    weights=np.arange(1,k)**(-.7)
    letters=rng.choice(np.arange(1,k),(m,cols),p=weights/weights.sum())
    letters[:,ids[starts]]=np.arange(1,10)
    read=np.where(chosen,0,heads[idx[:,None],letters])[:,ids]
    for a,b,i,j in [('E1','W1',25,50),('E4','E5',21,43)]:
        for t in range(i,j):
            if data[a][t]!=data[b][t]:
                u,v=[starts[panels.index(k0)]+t for k0 in (a,b)]
                same=read[:,u]==read[:,v]
                assert np.all(read[:,u]*read[:,v])
                if (ids==ids[v]).sum()!=1:u,v=v,u
                assert (ids==ids[v]).sum()==1
                read[same,v]=heads[same,1+(letters[same,ids[v]]%(k-1))]
    x=np.empty_like(read);y=np.empty_like(read)
    perm=np.array(shuffles)
    for begin,n in zip(starts,lengths):
        root=np.arange(83)
        z=np.tile(root,(m,1))
        d=np.ones(m,dtype=int);r=np.zeros(m,dtype=int)
        direct=root.copy()
        for i in range(begin,begin+n):
            h=read[:,i];flip=h==0
            x[:,i]=(r+d*h+np.where(d<0,axis,0))%83
            assert direct[h[0]]==x[0,i]
            direct=direct[(axis[0]-root)%83] if flip[0] else np.roll(direct,-1)
            y[:,i]=z[idx,h]
            r+=d*(~flip);d[flip]*=-1
            q=z[flip]
            z=np.roll(z,-1,axis=1)
            z[flip]=np.take_along_axis(q,perm[flip],axis=1)
    for v in (x,y):assert not np.any((v[:,1:]==v[:,:-1])&(ts[1:]!=0))
    for v in (x,y):
        for a,b,i,j in [('E1','W1',1,50),('E4','E5',1,43)]:
            for t in range(i,j):
                u,w=[starts[panels.index(k0)]+t for k0 in (a,b)]
                assert np.all((v[:,u]==v[:,w])==(data[a][t]==data[b][t]))
    return score(x),score(y),float((read==0).mean()),sha256(read.tobytes()+heads.tobytes()+axis.tobytes()+perm.tobytes()).hexdigest()
def main():
    obs=score(np.array([sum(data.values(),[])]))[0]
    print('observed',obs,flush=True)
    records=[];rng=np.random.default_rng(2107)
    for interior in (False,True):
        for k in (26,37):
            for p in (.10,.20,.30):
                x,y,f,key=sample(rng,1024,k,p,interior)
                def summarize(a):
                    return dict(joint=int(((a[:,0]>=obs[0])&(a[:,1]>=obs[1])).sum()),enough=int((a[:,0]>=obs[0]).sum()),similar=int((abs(a[:,0]-obs[0])<=2).sum()),spaced=int(((abs(a[:,0]-obs[0])<=2)&(a[:,1]>=obs[1])).sum()),quantiles=np.quantile(a,[.025,.5,.975],axis=0).tolist(),at_or_below=(a<=obs).sum(0).tolist())
                print(interior,k,round(f,3),np.median(x,axis=0),np.median(y,axis=0),(x<=obs).sum(0),(y<=obs).sum(0),flush=True)
                records.append(dict(interior=interior,K=k,rate=f,proposal=p,flip=summarize(x),shuffle=summarize(y),key_hash=key))
    P.with_suffix('.json').write_text(json.dumps(dict(observed=obs.tolist(),metrics=['lag4','minimum within-panel start distance; 200 means no pair'],arms=records,seed=2107,trials=1024,coordinates='raw zero-based header-inclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [P,CORPUS,P.with_name('flip_cuts.py'),P.with_name('rotation_lower.py'),P.with_name('paperclip_three_distances.py')]}),indent=1))
if __name__=='__main__':main()
