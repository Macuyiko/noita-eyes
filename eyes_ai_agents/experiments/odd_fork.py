from gap_bridge import *
from itertools import permutations, product
p=Path(__file__)
def exhaustive(n=6,k=3):
 idt=tuple(range(n));S=[r for r in permutations(idt) if all(r[r[i]]==i for i in idt)]
 stats=Counter()
 for a,b in product(S,repeat=2):
  R=[a,b];odd=set();g=idt
  while True:
   t=tuple(g[j] for j in a)
   if t in odd:break
   odd.add(t);g=tuple(t[j] for j in b)
  assert all(t[t[j]]==j for t in odd for j in idt)
  for cc in product(range(2),repeat=k):
   if any(R[c][i]<k for i,c in enumerate(cc)):continue
   stats['guarded']+=1
   runs=defaultdict(set)
   for h in product(range(k),repeat=5):
    # position of the second emitted card after the next three moves
    x=h[1]
    for j in h[1:4]:x=R[cc[j]][x]
    if x!=h[4]:continue
    stats['returns']+=1
    assert cc[h[2]]!=cc[h[3]]
    # entry position of the fourth output, tracing in reverse
    x=h[3]
    for j in h[2::-1]:x=R[cc[j]][x]
    runs[h[0],cc[h[1]],h[3]].add(x)
   for (u,c,j),xs in runs.items():
    assert len(xs)==1
    v=next(iter(xs))
    for t in odd:
     if t[v]==u and u!=v:
      stats['cross']+=1;assert t[u]==v
 return stats
def audit(q):
 deck=q['deck'];R=q['rows'];cc=q['colors'];heads=q['heads'];n=len(cc)
 assert sorted(deck)==list(range(83))
 assert all(len(r)==83 and all(r[r[j]]==j for j in range(83)) for r in R)
 assert all(0<=c<len(R) for c in cc)
 unsafe=[(i,R[t][i]) for i,t in enumerate(cc) if R[t][i]<n]
 assert bool(unsafe)!=q['guard']
 def play(d,word):
  out=[]
  for h in word:
   assert 0<=h<n
   out.append(d[h]);d=[d[j] for j in R[cc[h]]]
  return d,out
 root=play(deck,[0])[0]
 outputs=[]
 for i,h in enumerate(heads):
  pre=[0]*45+([0]*24+q['connector'] if i else [])
  d=play(root,pre)[0]
  outputs.append(play(d,h)[1])
 assert outputs==q['observed']
 for j in (0,1,3,4):assert (heads[0][j]==heads[1][j])==(j!=q['drop'])
 if q['drop']==1:assert cc[heads[0][1]]!=cc[heads[1][1]]
 return dict(unsafe=unsafe,key=sha(json.dumps(q,sort_keys=True).encode()))
if __name__=='__main__':
 X=D['E2'][46:51];Y=D['W1'][71:76]
 assert X[1]==X[4] and Y[1]==Y[4] and X[0]==Y[3] and X[3]!=Y[0]
 for j in (0,1,3,4):
  assert (('W1',41+j),('E2',46+j)) in edges and (('W1',41+j),('W1',71+j)) in edges
 assert D['W1'][42]!=Y[1]
 raw=p.with_name('odd_fork_build.json').read_bytes()
 keys=json.loads(raw);controls=[]
 for i,q in enumerate(keys):
  if i==3:continue # no need to drop offset 4 under the guard
  assert q['observed']==[X,Y if i!=7 else [X[3]]+Y[1:]]
  assert len(q['rows'])==(3 if i==5 else 2) and len(q['connector'])==(2 if i==6 else 1)
  controls.append(audit(q))
 stats=exhaustive();print(stats)
 p.with_suffix('.json').write_text(json.dumps(dict(corpus=sha(C.read_bytes()),script=sha(p.read_bytes()),keys=sha(raw),generator=sha(p.with_name('odd_fork_build.py').read_bytes()),coordinates='raw zero based E2[46,51) W1[71,76)',actual=[X,Y],forced=X[3],controls=controls,small=stats),indent=2))
