from orbit_spacing import *
p=Path(__file__)
source=p.with_name('orbit_spacing.json').read_bytes()
forms=sum([f['passed'] for f in json.loads(source)['results'].values()],[])
EA=[(16,6),(41,42),(47,26),(68,67)]
EB=[(16,13),(72,42),(44,26),(46,67)]
def chart(o,side,limit=10,plant=None):
 m=cp_model.CpModel()
 X=[m.new_bool_var('x') for _ in o]
 for c in ac:m.add(X[c]==1)
 for c in bc:m.add(X[c]==0)
 for (k,i),(l,j) in edges:m.add(X[D[k][i]]==X[D[l][j]])
 m.add(X[16]==side)
 if plant:
  for c in o:m.add(X[c]==int(c in plant))
 def diffs(P,side):
  return [sum(X[x] if side else 1-X[x] for x in span(o,e)) for e in P]
 a=diffs(A,1);b=diffs(B,0)
 for i in [1,2,3]:m.add(a[i]==a[0])
 for i in [1,2]:
  t=m.new_bool_var('u')
  m.add(b[i]==b[0]).only_enforce_if(t)
  m.add(b[i]==b[3]).only_enforce_if(t.Not())
 e=diffs(EA if side else EB,side)
 if side:
  f=m.new_int_var(1,76,'second')
  for i in [1,2,3]:
   t=m.new_bool_var('w')
   m.add(e[i]==e[0]).only_enforce_if(t)
   m.add(e[i]==f).only_enforce_if(t.Not())
 else:
  for i in [1,2,3]:m.add(e[i]==e[0])
 s=cp_model.CpSolver();s.parameters.num_search_workers=6;s.parameters.max_time_in_seconds=limit
 status=s.solve(m)
 if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return s.status_name(status)
 c=[x for x in o if s.value(X[x])];other=[x for x in o if x not in c]
 _,db=check(c,other)
 r=c if side else other
 ds=[(r.index(v)-r.index(u))%len(r) for u,v in (EA if side else EB)]
 assert len(set(ds))<=1+side
 return dict(c=c,db=db,ds=ds)
