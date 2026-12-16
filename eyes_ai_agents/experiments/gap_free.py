from gap_bridge import *
from collections import defaultdict,Counter
from itertools import product
raw=p.with_suffix('.json').read_bytes()
def cores():
 x,=[i for i in range(83) if rows[0][i]==rows[1][i]]
 y=rows[0][x]
 for a,b,c,d,f,h in sorted(set(list(screen(rows))[:-1])):
  def back(i):return inv[0][inv[a][inv[b][inv[d][i]]]]
  for ca,cb in product(range(2),repeat=2):
   A=inv[ca][inv[cb][inv[c][back(h)]]];B=inv[cb][inv[c][back(f)]]
   H=[A,B,inv[c][x],None,f,rows[a][y],None,h,rows[a][y],None,y]
   if all(i==None or (i<37 and colors[i]==k) for i,k in zip(H,[ca,cb,c,0,a,b,0,a,b,0,1-a])):yield H,d
def tails(H,d):
 masks=defaultdict(list)
 for pre in product(range(2),repeat=10):
  for u,w in product(range(2),repeat=2):
   mid=[colors[i] if i!=None else 0 for i in H]
   mid[3],mid[6],mid[9]=u,u^d,w
   seq=pre+tuple(mid)
   order=forward(seq+(0,))
   def move(i,j,x):return order[j].index(order[i][x])
   tags={i:order[10+i][H[i]] for i in range(5) if i!=3}
   if len(set(tags.values()))!=4:continue
   if any(order[10+i][H[i]]!=tags[j] for i,j in [(7,0),(10,1),(5,2),(8,4)]):continue
   k=move(14,1,H[4])
   if k>=37 or colors[k]!=pre[1]:continue
   def pairs(i,j):
    for x in range(37):
     if colors[x]!=pre[i] or order[i][x] in tags.values():continue
     y=move(i,j,x)
     if y<37 and (j==21 or colors[y]==pre[j]):yield x,y
   for r,t in pairs(4,21):
    for l,m in pairs(0,8):
     if order[4][r]!=order[0][l]:
      masks[k,r,t,l,m].append(seq+(colors[t],))
 return masks
def pool(H,d):
 masks=tails(H,d)
 late=defaultdict(set)
 for pre in product(range(2),repeat=6):
  for u,w in product(range(2),repeat=2):
   mid=[colors[i] if i!=None else 0 for i in H]
   mid[3],mid[6],mid[9]=u,u^d,w
   order=forward(pre+tuple(mid)+(0,))
   tags={order[6+i][H[i]] for i in (0,1,2,4)}
   for r in range(37):
    if colors[r]!=pre[0] or order[0][r] in tags:continue
    t=order[-1].index(r)
    if t<37:late[r,t].add((u,w))
 result=defaultdict(list)
 for (k,r,t,l,m),v in masks.items():
  if len(late[r,t])<3:continue
  for e,b in product(v,repeat=2):
   result[e,b].append((k,r,t,l,m))
 return result
from gap_root import matching
import numpy as np
from functools import lru_cache
def prefix(n):
 words=list(product(range(2),repeat=n))
 orders=[forward(w+(0,)) for w in words]
 return words,np.array([o[-1] for o in orders]),np.array([[int(i<37 and colors[i]==w[4]) for i in inverse(o[4])] for w,o in zip(words,orders)],bool)
E,eo,ok48=prefix(10);W,wo,_=prefix(5)
ei=np.argsort(eo);wi=np.argsort(wo)
def cross(e,w,H,stats):
 a=forward(e);b=forward(w)
 def fits(o,t,k):
  return np.array([x<37 and colors[x]==k for x in inverse(o[t])])
 mask=np.ones((1024,32),bool)
 for i,j,c in [(1,16,13),(4,19,49)]:
  assert D['E2'][45+i]==D['W1'][30+j]==c
  mask &= fits(b,j,w[j])[wi[:,eo[:,a[10+i][H[i]]]]].T
  stats[c]+=int(mask.sum())
 for i,j,c in [(4,6,19),(0,7,47)]:
  assert D['W1'][40+i]==D['E2'][35+j]==c
  mask &= fits(a,j,e[j])[ei[:,wo[:,b[10+i][H[i]]]]]
  stats[c]+=int(mask.sum())
 mask &= ok48[:,wo[:,b[12][H[2]]]]
 stats[48]+=int(mask.sum())
 return zip(*np.nonzero(mask))
ALL=(1<<83)-1
@lru_cache(maxsize=8192)
def side(k,word):
 dom={};o=list(range(83));orders=[]
 for c,t in zip(D[k][25:],word):
  orders.append(o)
  dom[c]=dom.get(c,ALL)&sum(1<<o[i] for i,u in enumerate(colors) if u==t)
  if not dom[c]:return None
  o=[o[j] for j in inv[t]]
 return dom,orders
def check(e,w,H,choices,collect=None):
 x=side('E2',e);y=side('W1',w)
 if not x or not y:return
 a,ao=x;b,bo=y
 d=a|b
 for c in a.keys()&b.keys():
  d[c]=a[c]&b[c]
  if not d[c]:return
 for k,o,n in [('E2',ao,20),('W1',bo,15)]:
  for i,h in enumerate(H):
   if h==None:continue
   c=D[k][25+n+i]
   d[c]&=1<<o[n+i][h]
   if not d[c]:return
 for choice in choices:
  v=d.copy()
  for k,o,n in [('E2',ao,20),('W1',bo,15)]:
   for j,h in zip((-9,-6,11,-10,-2),choice):
    v[D[k][25+n+j]]&=1<<o[n+j][h]
  if all(v.values()) and matching(v):
   if collect is None:return choice
   collect.append((choice,v))
if __name__=='__main__':
 results=[]
 for H,d in cores():
  P=pool(H,d);stats=Counter();passed=[];tests=[]
  for record in json.loads(raw)['keys']:
   key=record['key'];replay(key)
   if key['heads']['W1'][10]!=H[0]:continue
   pair=tuple(tuple(colors[x] for x in key['heads'][k][:22]) for k in ('E2','W1'))
   assert tuple(key['heads']['W1'][j] for j in (1,4,21,0,8)) in P[pair]
   tests.append(record['audit']['key_sha'])
  for (e,w),choices in P.items():
   for i,j in cross(e,w,H,stats):
    x=check(E[i]+e,W[j]+w,H,choices)
    if x:passed.append((E[i]+e,W[j]+w,x))
  print(H,len(P),stats,len(passed),sum(e[10:]!=w[5:] for e,w,c in passed),flush=True)
  results.append(dict(head=H,controls=tests,early=len(P),asymmetric=sum(e!=w for e,w in P),cross=stats,passed=passed))
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(results=results,script=sha(q.read_bytes()),corpus=sha(C.read_bytes()),source=sha(raw),coordinates='raw zero based E2[25,57) and W1[25,52)')))
