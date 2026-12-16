from gap_agree_screen import *
from fresh_inputs import policies,components
from collections import defaultdict
from copy import deepcopy
p=Path(__file__)
source=p.with_name('gap_agree.json').read_bytes()
z=json.loads(source)['keys'][2]['key']
rows=z['rows']; colors=z['colors']; inv=list(map(inverse,rows))
rng=random.Random(2152)
bounds={'E2':(35,98),'W1':(30,90),'E4':(68,101),'W4':(71,104)}
cells=[(k,i) for k,(a,b) in bounds.items() for i in range(a,b)]
edges=[(x,y) for x,y,*_ in policies(D)[1] if x in cells and y in cells]
def leads():
 d=defaultdict(lambda:defaultdict(list))
 for j,h in enumerate(z['heads']):
  for r in range(37):
   for tail in product(range(2),repeat=5):
    seq=[colors[r],*tail]+[colors[i] for i in h[:11]]
    t=r
    for i,k in enumerate(seq):
     if i>=6 and i-6 not in gaps and t==h[i-6]:break
     t=rows[k][t]
    else:
     if t<37:d[r,t][j].append(seq+[colors[t]])
 return {x:v for x,v in d.items() if len(v)>=3}
assert len(edges)==60
def forward(seq):
 a=list(range(83));out=[]
 for k in seq:
  out.append(a);a=[a[i] for i in inv[k]]
 return out
def earlier(r,t,j,seq):
 h=z['heads'][j]
 for pre in product(range(2),repeat=4):
  order=forward(list(pre)+seq)
  a=inverse(order[1])[order[14][h[4]]]
  if a>=37 or colors[a]!=pre[1]:continue
  if not any(colors[i]==pre[0] and order[0][i] in [order[8][u] for u in range(37) if colors[u]==seq[4]] for i in range(37)):continue
  yield list(pre)
def schedules():
 pool=[]
 for (r,t),v in leads().items():
  for j,options in v.items():
   for seq in options:
    for pre in earlier(r,t,j,seq):pool.append((r,t,v,j,pre+seq))
 print('early pool',len(pool),flush=True)
 for trial in range(100000):
  r,t,v,j,early=rng.choice(pool)
  w=[j,None,j,None];w[1],w[3]=rng.sample(sorted(set(v)-{j}),2)
  schedule={};pins={}
  for n,(k,s) in enumerate(starts):
   if n%2==0:
    lo,hi=bounds[k]
    schedule[k]=[rng.randrange(2) for _ in range(hi-lo)]
    schedule[k][:22]=early
   else:
    lo,hi=bounds[k]
    schedule[k][s-6-lo:s+12-lo]=rng.choice(v[w[n]])
    i=12 if k=='E2' else 14
    schedule[k][s+i-lo:]=schedule[k][10+i:10+i+6]
   pins[k,s-6]=r;pins[k,s+11]=t
   for i,x in enumerate(z['heads'][w[n]][:11]):
    if i not in gaps:pins[k,s+i]=x
  schedule["E4"]=schedule["W4"]=[rng.randrange(2) for _ in range(33)]
  yield schedule,pins
def label(x):return x[0],D[x[0]][x[1]]
adj=defaultdict(list)
for x,y in edges:adj[x].append(y);adj[y].append(x)
by=defaultdict(list)
for x in cells:by[label(x)].append(x)
for group in by.values():
 for x in group[1:]:
  adj[x].append(group[0]);adj[group[0]].append(x)
trees=[];seen=set()
for x in cells:
 if x in seen:continue
 seen.add(x);q=[x];tree=[]
 for a in q:
  for b in adj[a]:
   if b not in seen:
    seen.add(b);q.append(b);tree.append((a,b,label(a)==label(b)))
 trees.append((q,tree))
trees.sort(key=lambda t:-len(t[0]))
def attempt(schedule,pins):
 O={};K={}
 for k,seq in schedule.items():
  for i,o in enumerate(forward(seq),bounds[k][0]):O[k,i]=o;K[k,i]=seq[i-bounds[k][0]]
 I={};occupied={};heads={};pending=[]
 for q,tree in trees:
  for x in q:
   if x not in pins:continue
   slot=O[x][pins[x]]
   if occupied.setdefault((x[0],slot),label(x))!=label(x):return
  # The root can be unpinned even in a pinned component.
  options=[]
  for h in ([pins[q[0]]] if q[0] in pins else range(37)):
   if colors[h]!=K[q[0]]:continue
   H={q[0]:h}
   for a,b,repeat in tree:
    u=H[a]
    if repeat:
     if b not in I:I[b]=inverse(O[b])
     u=I[b][O[a][u]]
    if u>=37 or colors[u]!=K[b] or pins.get(b,u)!=u:break
    H[b]=u
   else:
    slots={(x[0],O[x][H[x]]):label(x) for x in q}
    if len(slots)!=len(set(map(label,q))) or len(set(slots.values()))!=len(slots):continue
    if any(occupied.get(i,v)!=v for i,v in slots.items()):continue
    if any(b in H and H[a]!=H[b] for a in q for b in adj[a] if label(a)!=label(b)):continue
    options.append((slots,H))
  if not options:return
  if len(options)==1:
   slots,H=options[0];occupied.update(slots);heads.update(H)
  else:pending.append(options)
 for options in sorted(pending,key=len):
  for slots,H in options:
   if all(occupied.get(i,v)==v for i,v in slots.items()):
    occupied.update(slots);heads.update(H);break
  else:return
 decks={};hh={}
 for k,(a,b) in bounds.items():
  deck={i:v for (panel,i),(_,v) in occupied.items() if panel==k}
  free=iter(sorted(set(range(83))-set(deck.values())))
  decks[k]=[deck[i] if i in deck else next(free) for i in range(83)]
  hh[k]=[heads[k,i] for i in range(a,b)]
 return dict(rows=rows,colors=colors,decks=decks,heads=hh)
def replay(key):
 R=key['rows'];cc=key['colors'];H={}
 assert len(R)==2 and all(sorted(row)==list(range(83)) for row in R)
 assert sum(a==b for a,b in zip(*R))==1 and len(cc)==37
 assert all(R[c][i]>=37 for i,c in enumerate(cc))
 for k,(a,b) in bounds.items():
  d=key['decks'][k][:]
  assert sorted(d)==list(range(83)) and len(key['heads'][k])==b-a
  for i in range(a,b):
   x=d.index(D[k][i])
   assert x<37 and x==key['heads'][k][i-a]
   H[k,i]=x
   nxt=[None]*83
   for u,v in enumerate(R[cc[x]]):nxt[v]=d[u]
   d=nxt
 assert all(H[x]==H[y] for x,y in edges)
 words=[''.join(str(cc[H[k,s+i]]) for i in gaps) for k,s in starts]
 assert len(set(words))>=3
 return dict(words=words,used=len(set(H.values())),key_sha=sha(json.dumps(key,sort_keys=True).encode()))
if __name__=='__main__':
 audit(z)
 assert all(len({D[k][s-6],D[k][s+11]})==1 for k,s in starts)
 keys=[]
 for n,(sched,pins) in enumerate(schedules(),1):
  key=attempt(sched,pins)
  if not key:continue
  info=replay(key)
  broken=deepcopy(key)
  deck=broken['decks']['E2'];i=deck.index(D['E2'][35])
  deck[i],deck[37]=deck[37],deck[i]
  try:replay(broken)
  except AssertionError:pass
  else:raise ValueError('bad control')
  print(n,info,flush=True)
  keys.append(dict(trial=n,key=key,audit=info))
  if len(keys)==2:break
 assert len(keys)==2
 result=dict(corpus=sha(C.read_bytes()),dependency=sha(source),script=sha(p.read_bytes()),seed=2152,
     coordinates='raw zero based half open, separate entry per span',bounds=bounds,edges=edges,keys=keys)
 p.with_suffix('.json').write_text(json.dumps(result,indent=2))
