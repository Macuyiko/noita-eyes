from gap_bridge import *
import z3
p=Path(__file__)
copies=[D['E2'][46:51],D['W1'][71:76]]
tied=(0,1,3,4)
def build(drop=None,guard=True,classes=2,phase=1,correct=False):
 # 8 readable heads and 14 reserve slots. Fixed one- or two-step
 # connector. Each small permutation is extended with fixed points.
 n=22;k=8
 s=z3.Solver();s.set(timeout=10000)
 def vec(name,m,limit,distinct=False):
  v=[z3.Int(name+'_'+str(i)) for i in range(m)]
  for i in v:s.add(i>=0,i<limit)
  if distinct:s.add(z3.Distinct(v))
  return v
 def at(v,i):
  if isinstance(i,int):return v[i]
  y=v[-1]
  for j in reversed(range(len(v)-1)):y=z3.If(i==j,v[j],y)
  return y
 R=[vec('r'+str(i),n,n,True) for i in range(classes)]
 cc=vec('c',k,classes)
 for row in R:
  for i in range(n):s.add(at(row,row[i])==i)
 for i in range(k):
  if guard:s.add(at([r[i] for r in R],cc[i])>=k)
 def step(h,d):
  return [at([at(r,x) for r in R],at(cc,h)) for x in d]
 # Track only seven observed labels as positions.
 vals=[list(x) for x in copies]
 if correct:vals[1][0]=vals[0][3]
 cards=sorted(set(sum(vals,[])))
 origins=vec('d',len(cards),n,True)
 heads=[vec('a',5,k),vec('b',5,k)]
 for j in tied:
  if j!=drop:s.add(heads[0][j]==heads[1][j])
 connector=vec('p',phase,k)
 s.add(heads[0][0]==0,cc[0]==0)
 for copy in range(2):
  d=list(origins)
  if copy:
   for a in connector:d=step(a,d)
  for j in range(5):
   h=heads[copy][j]
   s.add(h==d[cards.index(vals[copy][j])])
   if j<4:d=step(h,d)
 result=s.check()
 print(drop,guard,classes,phase,correct,result,flush=True)
 if result!=z3.sat:return str(result)
 model=s.model()
 def take(v):return [model.eval(x).as_long() for x in v]
 deck=[None]*83
 for i,j in zip(take(origins),cards):deck[i]=j
 free=iter(sorted(set(range(83))-set(cards)))
 return dict(deck=[next(free) if x is None else x for x in deck],rows=[take(r)+list(range(n,83)) for r in R],
  colors=take(cc),heads=list(map(take,heads)),connector=take(connector),observed=vals,drop=drop,guard=guard)
if __name__=='__main__':
 jobs=[dict(drop=j) for j in tied]+[dict(guard=False),dict(classes=3),dict(phase=2),dict(correct=True)]
 cases=[build(**j) for j in jobs]
 p.with_suffix('.json').write_text(json.dumps(cases))
