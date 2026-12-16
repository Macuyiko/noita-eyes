from gap_bridge import *
import numpy as np
from itertools import combinations
p=Path(__file__)
# Child groups retain their entire observed suffix under one permutation.
forks=[(25,['E1 W1','E2']),(21,['E4 E5','W4']),(10,['E3','E4 W4 E5']),(6,['W2','W3','E3 E4 W4 E5']),(3,['E1 W1 E2','W2 W3 E3 E4 W4 E5'])]
names=list(D);seed=2162;N=20000
raw=np.array([D[k][1:74] for k in names])
def ids(group):return [names.index(k) for k in group.split()]
def batch(n,rng):
 maps=np.broadcast_to(np.arange(83),(n,9,83)).copy()
 for t,parts in forks:
  fixed=set(D[parts[0].split()[0]][1:t]);free=np.array(sorted(set(range(83))-fixed))
  used=[]
  # sample siblings jointly conditional on their sets of first symbols
  # remaining disjoint (one child can have two stutter starts)
  pending=np.arange(n)
  while len(pending):
   good=np.ones(len(pending),dtype=bool)
   prev=[];perms=[]
   for g in parts:
    js=ids(g)
    a=np.broadcast_to(np.arange(83),(len(pending),83)).copy()
    a[:,free]=rng.permuted(np.broadcast_to(free,(len(pending),len(free))),axis=1)
    first=np.array([a[np.arange(len(pending)),maps[pending,j,raw[j,t-1]]] for j in js])
    for v in prev:good&=~(first[:,None,:]==v[None,:,:]).any(axis=(0,1))
    prev.append(first);perms.append((js,a))
   ii=pending[good]
   for js,a in perms:
    for j in js:maps[ii,j,:]=np.take_along_axis(a[good],maps[ii,j,:],axis=1)
   pending=pending[~good]
 y=np.take_along_axis(maps,np.broadcast_to(raw,(n,*raw.shape)),axis=2)
 return y
def score(y):
 # Each anchor is the earlier of two positions. Offset 0 once, others both directions.
 out=np.zeros((len(y),len(forks),3,9),dtype=np.int32)
 for f,(t,groups) in enumerate(forks):
  for g,h in combinations(groups,2):
   a=y[:,ids(g),t-1:t+43];b=y[:,ids(h),t-1:t+43]
   for j in range(9):
    for u,v in [(a,b)]+([(b,a)] if j else []):
     for i in range(u.shape[1]):
      m=u[:,i,:36]
      hit=(m[:,None,:]==v[:,:,j:j+36]).any(axis=1)
      if i:hit&=~(m[:,None,:]==u[:,:i,:36]).any(axis=1)
      out[:,f,:,j]+=hit.reshape(len(y),3,12).sum(axis=2)
 return out
def ref(d):
 out=np.zeros((5,3,9),dtype=int)
 for f,(t,groups) in enumerate(forks):
  for g,h in combinations(groups,2):
   for j in range(9):
    for i in range(36):
     for a,b in [(g,h)]+([(h,g)] if j else []):
      out[f,i//12,j]+=len(set(d[ids(a),t-1+i])&set(d[ids(b),t-1+i+j]))
 return out
if __name__=='__main__':
 assert all(len(v)>=74 for v in D.values())
 for t,groups in forks:
  assert len({tuple(D[k][1:t]) for g in groups for k in g.split()})==1
 rng=np.random.default_rng(seed)
 obs=score(raw[None])[0];assert np.array_equal(obs,ref(raw))
 sims=[]
 for i in range(N//500):
  y=batch(500,rng);a=score(y);sims.append(a)
  assert np.array_equal(a[0],ref(y[0]))
  for g in ('E1 W1','E4 E5'):
   u,v=ids(g);assert ((y[:,u,:]==y[:,v,:])==(raw[u]==raw[v])).all()
  for j in range(9):assert np.array_equal(y[0,j,:,None]==y[0,j,None,:],raw[j,:,None]==raw[j,None,:])
 sims=np.concatenate(sims);x=obs.sum(axis=0);z=sims.sum(axis=1)
 def measure(v):
  return np.stack((v[...,0],v[...,1],2*v[...,0]-v[...,1],v[...,2:5].sum(axis=-1),v[...,5:].sum(axis=-1)),axis=-1)
 m=measure(x);b=measure(z)
 print(x,z.mean(axis=0),m,b.mean(axis=0),((b>=m).sum(axis=0)),(b<=m).sum(axis=0))
 print(obs[:,:,0],obs[:,:,1])
 p.with_suffix('.json').write_text(json.dumps(dict(seed=seed,N=N,script=sha(p.read_bytes()),corpus=sha(C.read_bytes()),forks=forks,coordinates='raw body positions, earlier anchor in consecutive windows of 12 after each split, evaluated ends through offset 8',obs=obs.tolist(),mean=sims.mean(axis=0).tolist(),scores=m.tolist(),high=(b>=m).sum(axis=0).tolist(),low=(b<=m).sum(axis=0).tolist(),hist=[dict(Counter(map(int,b[:,i,2]))) for i in range(3)]),indent=1))
