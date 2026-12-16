from fork_offsets import *
from itertools import permutations
from collections import defaultdict
p=Path(__file__)
def blocks():
 # Only split at branch positions and endpoints of first windows.
 cuts=sorted({t+i for t,_ in forks for i in [0,12]})
 for lo,hi in zip(cuts,cuts[1:]):
  for g in ['E1 W1','E2','W2','W3','E3','E4 E5','W4']:
   js=ids(g)
   if lo<25 and g=='E2':continue
   if lo<25 and g=='E1 W1':js=ids('E1 W1 E2')
   if lo<21 and g=='W4':continue
   if lo<21 and g=='E4 E5':js=ids('E4 W4 E5')
   if lo<10 and g=='E4 E5':continue
   if lo<10 and g=='E3':js=ids('E3 E4 W4 E5')
   if lo<6 and g in ('W3','E3'):continue
   if lo<6 and g=='W2':js=ids('W2 W3 E3 E4 W4 E5')
   yield lo,hi,js
def generate(rng,n,preserve):
 y=np.broadcast_to(raw,(n,*raw.shape)).copy()
 for lo,hi,js in blocks():
  if hi-lo<2:continue
  if preserve:
   pattern=defaultdict(list)
   for i in range(lo-1,hi-1):
    pattern[tuple(raw[j,i]==raw[h,i] for j,h in combinations(js,2))].append(i)
   groups=list(pattern.values())
  else:groups=[list(range(lo-1,hi-1))]
  for g in groups:
   if len(g)<2:continue
   indices=rng.permuted(np.broadcast_to(g,(n,len(g))),axis=1)
   for j in js:y[:,j,g]=raw[j,indices]
 ok=~(y[:,:,:36]==y[:,:,1:37]).any(axis=(1,2))
 for t,gs in forks:
  for a,b in combinations(gs,2):
   ok&=~(y[:,ids(a),t-1][:,:,None]==y[:,ids(b),t-1][:,None,:]).any(axis=(1,2))
 return y[ok]
def first(y):
 out=np.zeros((len(y),5,12),int)
 for f,(t,gs) in enumerate(forks):
  for g,h in combinations(gs,2):
   a=y[:,ids(g),t-1:t+11];b=y[:,ids(h),t-1:t+11]
   for i in range(a.shape[1]):
    hit=(a[:,i,None,:]==b).any(axis=1)
    if i:hit&=~(a[:,i,None,:]==a[:,:i,:]).any(axis=1)
    out[:,f]+=hit
 return out
if __name__=='__main__':
 seed=2163;rng=np.random.default_rng(seed);runs=[]
 obs=first(raw[None])[0]
 assert obs.sum()==6
 for preserve in [False,True]:
  parts=[];n=0
  while n<20000:
   y=generate(rng,3000,preserve)
   for t,gs in forks:
    assert np.all(np.sort(y[:,:,t-1:t+11],axis=2)==np.sort(raw[:,t-1:t+11],axis=1))
   if preserve:
    for g in ['E1 W1','E4 E5']:
     j,h=ids(g);assert ((y[:,j,:]==y[:,h,:])==(raw[j]==raw[h])).all()
   x=first(y)
   assert np.array_equal(x[0].sum(axis=1),ref(y[0])[:,0,0])
   n+=len(y);parts.append(x)
  v=np.concatenate(parts)[:20000];s=v.sum(axis=(1,2))
  print(preserve,s.mean(),sum(s>=6),v.sum(axis=2).mean(axis=0))
  runs.append(dict(mask=preserve,hist=dict(Counter(map(int,s))),high=int(sum(s>=6)),per_fork=v.sum(axis=2).mean(axis=0).tolist()))
 p.with_suffix('.json').write_text(json.dumps(dict(runs=runs,seed=seed,obs=obs.tolist(),script=sha(p.read_bytes()),dependency=sha(p.with_name('fork_offsets.py').read_bytes()),corpus=sha(C.read_bytes()),coordinates='raw zero based first 12 after splits'),indent=2))
