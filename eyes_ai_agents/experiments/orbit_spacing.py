from orbit_replay import *
from suffix_ring_glyph_orders.run import finite_family,canonical
from ortools.sat.python import cp_model
import itertools
p=Path(__file__)
A=[(64,6),(41,57),(47,48),(68,17)]
B=[(49,13),(72,23),(44,19),(46,13)]
def flat(pairs):return {x for e in pairs for x in e}
ac=flat(A)|{5,10,62};bc=flat(B)
def check(a,b):
 assert set(a)>=ac and set(b)>=bc and sorted(a+b)==list(range(83))
 assert all((D[k][i] in a)==(D[l][j] in a) for (k,i),(l,j) in edges)
 def diffs(o,pairs):return [(o.index(y)-o.index(x))%len(o) for x,y in pairs]
 s,t=diffs(a,A),diffs(b,B)
 assert len(set(s))==1 and set(t)=={t[0],t[3]} and t[0]!=t[3]
 return s,t
def ordered(o,pairs):
 a,b=zip(*pairs)
 if len(set(b))<len(b):return True
 x=sorted(range(len(a)),key=lambda i:o.index(a[i]))
 y=sorted(range(len(b)),key=lambda i:o.index(b[i]))
 i=y.index(x[0])
 return x==y[i:]+y[:i]
def span(o,e):
 i,j=map(o.index,e)
 return o[i:j] if i<j else o[i:]+o[:j]
def solve(o,fixed=False,dist=None):
 if not ordered(o,A):return 'order'
 spans=[span(o,e) for e in A+B]
 if max(len(ac.intersection(r)) for r in spans[:4])>min(len(set(r)-bc) for r in spans[:4]):return 'interval'
 m=cp_model.CpModel()
 X={};terms=[]
 def add(group,cap,forced=None):
  x=m.new_int_var(0,cap,'ac') if forced is None else forced
  terms.append(x)
  for c in group:X[c]=x
 for c in ac|bc:add([c],1,int(c in ac))
 linked=[{67,40,42,16,21,26},{63,79},{4,37},{66,60}]
 for group in linked:
  for c in group:add([c],1)
 for (k,i),(l,j) in edges:
  m.add(X[D[k][i]]==X[D[l][j]])
 groups=Counter(tuple(c in r for r in spans) for c in o if c not in X)
 sums=[(bits,m.new_int_var(0,cap,'count')) for bits,cap in groups.items()]
 total=sum(terms)+sum(x for bits,x in sums)
 if fixed:m.add(total==42)
 v=[]
 for i,r in enumerate(spans):
  ct=sum(X[c] for c in r if c in X)+sum(x for bits,x in sums if bits[i])
  v.append(ct if i<4 else len(r)-ct)
 for i in [1,2,3]:m.add(v[i]==v[0])
 if dist is not None:
  delta=(v[4]-v[7]) if len(spans[4])>len(spans[7]) else (v[7]-v[4])
  t=m.new_bool_var('side')
  m.add(delta==dist).only_enforce_if(t)
  m.add(83-total-delta==dist).only_enforce_if(t.Not())
  m.add(total<=83-2*dist)
 for i in [5,6]:
  t=m.new_bool_var('u')
  m.add(v[i]==v[4]).only_enforce_if(t)
  m.add(v[i]==v[7]).only_enforce_if(t.Not())
 s=cp_model.CpSolver();s.parameters.num_search_workers=4;s.parameters.max_time_in_seconds=2
 status=s.solve(m)
 if status==cp_model.INFEASIBLE:return 'equations'
 if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return 'unknown'
 remain={bits:s.value(x) for bits,x in sums}
 a=[]
 for c in o:
  if c in X:
   if s.value(X[c]):a.append(c)
  else:
   mask=tuple(c in r for r in spans)
   if remain[mask]:a.append(c);remain[mask]-=1
 b=[c for c in o if c not in a];check(a,b)
 return a
if __name__=='__main__':
 z,dep=get('open');deck=z['deck']
 print(check(deck[41:],deck[:41]))
 rng=random.Random(2158)
 controls=[]
 for i in range(12):
  L=deck[41:];R=deck[:41];o=[]
  while L or R:o.append((L if not R or L and rng.randrange(2) else R).pop(0))
  assert isinstance(solve(canonical(o),True,1),list)
  controls.append(sha(bytes(o)))
 F=finite_family()
 assert len(F)==2880
 results={}
 for family,orders in [('glyph',F),('stride',{canonical([i*j%83 for i in range(83)]):j for j in range(1,42)})]:
  counts=Counter();passed=[]
  for o,spec in orders.items():
   r=solve(o)
   if isinstance(r,str):counts[r]+=1;continue
   f=solve(o,True);counts['pass']+=1
   counts['fixed' if isinstance(f,list) else 'fixed_'+f]+=1
   distances={}
   for fixed in (False,True):
    if fixed and not isinstance(f,list):continue
    values=[]
    for dist in range(1,21 if fixed else 37):
     result=solve(o,fixed,dist)
     assert result!='unknown'
     if isinstance(result,list):
      b=[c for c in o if c not in result]
      diff=abs(b.index(46)-b.index(49));assert min(diff,len(b)-diff)==dist
      values.append(dist)
    distances[str(fixed)]=values
   print(spec,distances)
   passed.append(dict(order=o,spec=spec,a=r,fixed=f,distances=distances))
  print(family,counts,flush=True)
  results[family]=dict(counts=counts,passed=passed)
 p.with_suffix('.json').write_text(json.dumps(dict(results=results,controls=controls,source=dep,script=sha(p.read_bytes()),generator=sha(p.with_name('suffix_ring_glyph_orders').joinpath('run.py').read_bytes()),corpus=sha(C.read_bytes()),coordinates='raw zero based four starts 45/80 E2,40/70 W1')))
