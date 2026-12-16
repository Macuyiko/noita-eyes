from gap_agree import *
from collections import Counter
import itertools
def inverse(row):
 q=[0]*83
 for i,j in enumerate(row):q[j]=i
 return q
def screen(rows):
 common=[x for x in range(83) if rows[0][x]==rows[1][x]]
 assert len(common)==1
 x=common[0];y=rows[0][x]
 inv=list(map(inverse,rows))
 result=0
 for a,b,parity in itertools.product(range(2),repeat=3):
  # a = class(4)=class(7), b = class(5)=class(8)
  z=rows[a][y]
  f=inv[a][inv[b][x]]
  def back(h,u):return inv[u][inv[a][inv[b][inv[u^parity][h]]]]
  if back(f,0)!=back(f,1):continue
  result=max(result,1)
  for c in range(2):
   slots=[(y,1-a),(z,b),(f,a),(inv[c][x],c)]
   if len(set(slots))!=len({j for j,k in slots}):continue
   if {j for j,k in slots}&{rows[k][j] for j,k in slots}:continue
   result=max(result,2)
   for h in range(83):
    if h==f or back(h,0)!=back(h,1):continue
    tmp=slots+[(h,a)]
    if len(set(tmp))!=len({j for j,k in tmp}):continue
    if {j for j,k in tmp}&{rows[k][j] for j,k in tmp}:continue
    result=max(result,3)
    # Back through the first shared three moves for A and final two for B.
    A,B=back(h,0),back(f,0)
    for ca,cb in itertools.product(range(2),repeat=2):
     h1=inv[cb][inv[c][B]];h0=inv[ca][inv[cb][inv[c][A]]]
     required=tmp+[(h1,cb),(h0,ca)]
     if len(set(required))!=len({j for j,k in required}):continue
     if {j for j,k in required}&{rows[k][j] for j,k in required}:continue
     # The tracked outputs must have exactly the observed equality pattern.
     for gap in (0,1):
      word=[ca,cb,c,gap,a,b,gap^parity,a,b,0,1-a]
      order=list(range(83));tags=[]
      for k,sym in zip(word,[h0,h1,inv[c][x],None,f,z,None,h,z,None,y]):
       tags.append(order[sym] if sym!=None else None)
       order=[order[i] for i in inv[k]]
      if len(set(tags)-{None})!=4 or any(tags[i]!=tags[j] for i,j in [(0,7),(1,10),(2,5),(4,8)]):break
     else:
      yield a,b,c,parity,f,h
      result=4
 yield result
if __name__=="__main__":
 p=Path(__file__)
 raw=p.with_name('gap_agree.json').read_bytes()
 z=json.loads(raw)['keys'][2]['key']
 audit(z)
 h=z['heads'][0];cls=z['colors']
 required=(cls[h[4]],cls[h[5]],cls[h[2]],z['words'][0][0]^z['words'][0][1],h[4],h[7])
 assert required in list(screen(z['rows']))
 rng=random.Random(2151);stats=Counter()
 for i in range(20000):
  a=rng.sample(range(83),83)
  while True:
   b=rng.sample(range(83),83)
   if sum(x==y for x,y in zip(a,b))==1:break
  stats[list(screen([a,b]))[-1]]+=1
 print(stats)
 p.with_suffix('.json').write_text(json.dumps(dict(corpus=sha(C.read_bytes()),dependency=sha(raw),script=sha(p.read_bytes()),control=list(required),stages=stats),indent=2))
