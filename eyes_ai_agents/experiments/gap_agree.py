from clip_stutter import D,C,sha,Path,random,json
from itertools import product
starts=[('E2',45),('E2',80),('W1',40),('W1',70)]
gaps=[3,6,9]
def project(words,common,classes,join=None,guard=True):
 # States are positions of previously emitted cards, old slot -> new slot.
 idx=iter(range(10000));hs={j:next(idx) for j in range(12) if j not in gaps}
 edges=[];heads=[];moves=[];links=[];tracked={}
 for w in words:
  h=[hs[j] if j in hs else next(idx) for j in range(12)]
  m=[classes[j] if j in hs else w[gaps.index(j)] for j in range(12)]
  heads.append(h);moves.append(m)
  for s,t in [(0,7),(1,10),(2,5),(4,8)]:
   x=h[s]
   for j in range(s,t):
    y=h[t] if j+1==t else next(idx)
    if len(heads)==1:tracked[s,j]=x
    edges.append((x,m[j],y));x=y
 if join:links.append((tracked[join[0]],tracked[join[1]]))
 # Collisions on the same row imply equal sources or destinations.
 # Pairs of identical input/output edges across rows count as agreements.
 n=next(idx);parent=list(range(n))
 def root(x):
  while parent[x]!=x:x=parent[x]
  return x
 def merge(x,y):
  x=root(x);y=root(y)
  if x==y:return False
  parent[y]=x;return True
 while True:
  change=False;f={};b={}
  for x,k,y in edges:
   x=root(x);y=root(y)
   if (x,k) in f:change|=merge(f[x,k],y)
   if (y,k) in b:change|=merge(b[y,k],x)
   f[x,k]=y;b[y,k]=x
  if change:continue
  # The indicated shared source groups are forced by the proposed histories.
  for u,v in links:change|=merge(u,v)
  if change:continue
  shared={x for x,k in f if k==0 and f.get((x,1))==f[x,0]}
  if common==1 and len(shared)>1:
   for x in shared:merge(x,min(shared))
   continue
  if len(shared)>common:return
  break
 colors={}
 for h,m in zip(heads,moves):
  for x,k in zip(h,m):
   x=root(x)
   if colors.setdefault(x,k)!=k:return
 if guard and any(f.get((x,k)) in colors for x,k in colors.items()):return
 if len(colors)>37:return
 rename={x:i for i,x in enumerate(colors)}
 for x in range(n):
  if root(x) not in rename:rename[root(x)]=37+len(rename)-len(colors)
 if max(rename.values())>=83:return
 H=[[rename[root(x)] for x in h] for h in heads]
 fixed=[{rename[x]:rename[y] for (x,k),y in f.items() if k==r} for r in range(2)]
 return H,list(colors.values()),fixed
def fill(rows,rng,colors,agree,guard):
 from scipy.optimize import linear_sum_assignment
 import numpy as np
 cs=colors+[rng.randrange(2) for _ in range(37-len(colors))]
 out=[]
 for k,row in enumerate(rows):
  m=np.array([[rng.random() for _ in range(83)] for _ in range(83)])
  for i,t in enumerate(cs):
   if t==k:m[i,:37]=999 if guard else 100
  if k:
   for x,y in enumerate(out[0]):
    if row.get(x)!=y:m[x,y]=999
  for x,y in row.items():
   m[x,:]=999;m[x,y]=0
  _,q=linear_sum_assignment(m)
  if max(m[i,y] for i,y in enumerate(q))>1:return
  out.append(q.tolist())
 if sum(a==b for a,b in zip(*out))!=agree:return
 return cs,out
def solve(words,common,seed,attempts=250,join=None,guard=True,unequal=False):
 rng=random.Random(seed)
 for _ in range(attempts):
  c=[rng.randrange(2) for _ in range(12)]
  plan=project(words,common,c,join,guard)
  if not plan:continue
  hh,colors,fixed=plan
  if unequal and hh[0][5]==hh[0][8]:continue
  for _ in range(4):
   z=fill(fixed,rng,colors,common,guard)
   if not z:continue
   cs,rows=z;decks=[]
   for h,(k,s) in zip(hh,starts):
    deck={};order=list(range(83));valid=True
    for x,y in zip(h,D[k][s:s+12]):
     if deck.setdefault(order[x],y)!=y or len(set(deck.values()))<len(deck):valid=False;break
     order=[order[j] for j in sorted(range(83),key=rows[cs[x]].__getitem__)]
    if not valid:break
    free=iter(sorted(set(range(83))-set(deck.values())))
    decks.append([deck[i] if i in deck else next(free) for i in range(83)])
   if len(decks)==len(hh):return dict(heads=hh,colors=cs,rows=rows,decks=decks,words=words,common=common,guard=guard)
def audit(z):
 H,rows,colors,words=z['heads'],z['rows'],z['colors'],z['words']
 assert all(sorted(row)==list(range(83)) for row in rows)
 common=[i for i in range(83) if rows[0][i]==rows[1][i]]
 assert len(common)==z['common'] and len(colors)==37
 unsafe=[(i,rows[c][i]) for i,c in enumerate(colors) if rows[c][i]<37]
 assert len(unsafe)==int(not z['guard'])
 for j in set(range(12))-set(gaps):assert len({h[j] for h in H})==1
 assert len(H)==len(starts)==len(z['decks'])==len(words)
 for (k,s),h,w,deck in zip(starts,H,words,z['decks']):
  assert sorted(deck)==list(range(83)) and len(h)==12 and min(h)>=0 and max(h)<37
  assert [colors[h[i]] for i in gaps]==w
  for i,x in enumerate(h):
   y=D[k][s+i]
   assert deck[x]==y and deck.index(y)==x
   nxt=[None]*83
   for a,b in enumerate(rows[colors[x]]):nxt[b]=deck[a]
   deck=nxt
 if not common:assert len(set(map(tuple,words)))==1
 if len(common)==1:
  assert len({a^b for a,b,c in words})==1
  if len(set(map(tuple,words)))>=3:
   y=rows[0][common[0]]
   assert H[0][10]==y
   if not unsafe:assert H[0][5]==H[0][8]
   else:assert unsafe[0][0]==y and unsafe[0][1] in (H[0][5],H[0][8])
 return dict(common=common,unsafe=unsafe,equality=H[0][5]==H[0][8],key_sha=sha(json.dumps(z,sort_keys=True).encode()))
if __name__=="__main__":
 from fresh_inputs import policies,components
 ties=components(policies(D)[1])
 for j in set(range(12))-set(gaps):
  assert any(set((k,s+j) for k,s in starts)<=set(group) for group in ties)
 for k,s in starts:
  v=D[k][s:s+12]
  assert v[0]==v[7] and v[1]==v[10] and v[2]==v[5] and v[4]==v[8] and len(set(v))==8
 jobs=[('000 000 000 000',0,2151,None,True,True),
       ('000 110 000 110',1,2151,None,True,True),
       ('000 001 110 111',1,2151,None,True,False),
       ('000 001 110 111',2,2151,((2,3),(4,6)),True,True),
       ('000 001 110 111',1,2153,None,False,True)]
 keys=[]
 for w,n,seed,join,guard,unequal in jobs:
  z=solve([list(map(int,k)) for k in w.split()],n,seed,50,join,guard,unequal)
  a=audit(z);print(w,a)
  keys.append(dict(key=z,audit=a))
 p=Path(__file__)
 p.with_suffix('.json').write_text(json.dumps(dict(keys=keys,script=sha(p.read_bytes()),corpus=sha(C.read_bytes()),starts=starts,coordinates='raw zero based, each start plus [0,12)'),indent=2))
