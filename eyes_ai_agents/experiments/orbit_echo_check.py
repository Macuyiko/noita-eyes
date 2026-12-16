from orbit_echo import *
from orbit_replay import check as physical
from suffix_ring_glyph_orders.run import finite_family
from collections import Counter
import orbit_echo
p=Path(__file__)
def ranks(o,side,loose=True):
 # Count earlier selected labels at each anchored position.
 m=cp_model.CpModel()
 inC={i:m.new_bool_var('') for i in o}
 points=(flat(A) if loose else ac)|bc|{16,42,26,67}
 for c in points:m.add(inC[c]==(side if c in {16,42,26,67} else int(c in ac)))
 if not loose:
  for (k,i),(l,j) in edges:m.add(inC[D[k][i]]==inC[D[l][j]])
 q={}
 for i,c in enumerate(o):
  prefix=sum(inC[x] for x in o[:i])
  if c in points:q[c]=prefix if c in ac or (side and c not in bc) else i-prefix
 n=sum(inC.values())
 def spacing(i,j,size):return q[j]-q[i]+(size if o.index(j)<o.index(i) else 0)
 def two(v,outer):
  if outer:
   m.add(v[0]!=v[-1]);z=v[-1]
  else:z=m.new_int_var(1,82,'')
  for x in v[1:-1] if outer else v[1:]:
   b=m.new_bool_var('');m.add(x==v[0]).only_enforce_if(b);m.add(x==z).only_enforce_if(b.Not())
 def distances(i,j,size):
  out=[]
  for k,s in starts:
   x,y=D[k][s+i],D[k][s+j]
   out.append(spacing(y,x,size) if s%2 else spacing(x,y,size))
  return out
 a=distances(0,2,n);b=distances(1,4,83-n)
 for x in a[1:]:m.add(x==a[0])
 two(b,True)
 e=distances(0 if side else 1,11,n if side else 83-n)
 if side:two(e,False)
 else:
  for x in e[1:]:m.add(x==e[0])
 solver=cp_model.CpSolver()
 solver.parameters.num_search_workers=4;solver.parameters.max_time_in_seconds=10
 code=solver.solve(m)
 if code==cp_model.INFEASIBLE:return False
 assert code in (cp_model.OPTIMAL,cp_model.FEASIBLE)
 return [c for c in o if solver.value(inC[c])]
def main():
 results={};controls=[];rng=random.Random(2160)
 for side,tag in enumerate(['open','echo_plant']):
  z,digest=get(tag);assert physical(tag)['scored']>=92
  for i in range(10):
   left=z['deck'][:41];right=z['deck'][41:];o=[]
   while left or right:o.append((left if not right or left and rng.randrange(2) else right).pop(0))
   o=canonical(o)
   assert isinstance(chart(o,side,plant=z['deck'][41:]),dict)
   assert isinstance(chart(o,side),dict)
   assert ranks(o,side,False) and ranks(o,side)
   controls.append([digest,sha(bytes(o)),side])
 for spec in forms:
  for side in (0,1):assert chart(spec['order'],side)=='INFEASIBLE'
 for name,orders in [('stride',[canonical([i*t%83 for i in range(83)]) for t in range(1,42)]),('glyph',list(finite_family()))]:
  stats=Counter();relaxed=[]
  for o in orders:
   for s in (0,1):
    stats['tested']+=1
    r=ranks(o,s)
    if r:
     stats['loose']+=1
     relaxed.append([o,s,r])
     assert not ranks(o,s,False)
  print(name,stats,flush=True)
  results[name]=dict(stats=stats,loose=relaxed,order_sha=sha(json.dumps(orders).encode()))
 p.with_suffix('.json').write_text(json.dumps(dict(results=results,controls=controls,coordinates='raw zero based E2 45/80 W1 40/70 offsets [0,12)',hashes={v.name:sha(v.read_bytes()) for v in [p,Path(orbit_echo.__file__),p.with_name('orbit_spacing.py'),p.with_name('orbit_spacing.json'),p.with_name('suffix_ring_glyph_orders')/'run.py',C]})))
if __name__=='__main__':main()
