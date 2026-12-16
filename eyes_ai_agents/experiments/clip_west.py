from ortools.sat.python import cp_model as cp
from clip_stutter import C, D, S, sha, emit, random, json, Path

def test(rows,pin=None):
 m=cp.CpModel()
 def bit():return m.new_bool_var("")
 def var():return m.new_int_var(0,82,"")
 def mod(x):
  v=var();m.add(v==x+83*m.new_int_var(-2,2,""));return v
 ranks={x:var() for p in rows for x in p};m.add_all_different([r for x,r in ranks.items() if x is not None])
 if pin:
  for x in ranks:
   if x is not None:m.add(ranks[x]==pin.index(x))
 delta=var();m.add(delta<=41)
 o=0;prev=None;hh=[]
 for i,(x,y) in enumerate(rows):
  a,b=ranks[x],ranks[y];e=bit()
  m.add(b==mod(a+delta+2*e-1))
  h=var();m.add(h<82);m.add(a==mod(o+h+1-e))
  if prev is not None:
   m.add(mod(pr-o)<=h).only_enforce_if(~e);m.add(mod(pr-o)>h).only_enforce_if(e)
   m.add(mod(ps-o-delta)<=h).only_enforce_if(e);m.add(mod(ps-o-delta)>h).only_enforce_if(~e)
   for l in [0,1]:
    m.add(shift==head+1).only_enforce_if([prev if l else ~prev,e if l else ~e])
    m.add(a==mod(pr+2*l-1)).only_enforce_if([prev if l else ~prev,~e if l else e])
  shift=m.new_int_var_from_domain(cp.Domain.from_values([0,1,16,67,82]),"")
  for H,S in hh:
   z=bit();m.add(h!=H).only_enforce_if(z);m.add(shift==S).only_enforce_if(~z)
  hh.append((h,shift))
  o=mod(o+shift);prev=e;pr=a;ps=b;head=h
 sol=cp.CpSolver();sol.parameters.num_search_workers=12;sol.parameters.max_time_in_seconds=22
 status=sol.solve(m)
 result=dict(status=sol.status_name(status),seconds=sol.wall_time,branches=sol.num_branches)
 print(result,flush=True);return result
def options(rows):
 return [k for k in range(len(rows)+1) if not set(rows[:k])&set(rows[k:])]

def plant(seed):
 rng=random.Random(seed)
 c=rng.sample(range(83),83)
 table=rng.choices(S,k=82)
 heads=[0,15,66,81]
 for h in heads:table[h]=h+1
 word=rng.choices(heads,k=33)
 # Begin with a flip then sustain the new sign.
 word[0]=word[1]+1 if word[1]<81 else 80
 table[word[0]]=(word[0]-word[1])%83
 t=rng.randrange(1,42)
 a=emit(c,table,c[82],word)[1:]
 b=emit(c,table,c[t],word,t)[1:]
 assert all((c.index(y)-c.index(x)-t)%83 in [1,82] for x,y in zip(a,b))
 return list(zip(a,b)),c

def locked(a,b):
 # Only the two guaranteed translated tails. Independent starting phases.
 m=cp.CpModel()
 rank=[m.new_int_var(0,82,"") for _ in range(83)]
 m.add_all_different(rank);m.add(rank[43]==0)
 A=m.new_int_var(0,82,"")
 for j,rows in enumerate([a[2:],b[3:]]):
  for x,y in rows:
   if x is None:x=43
   m.add(rank[y]==rank[x]+A+16*j-83*m.new_int_var(0,2,""))
 s=cp.CpSolver();s.parameters.num_search_workers=12;s.parameters.max_time_in_seconds=8
 st=s.solve(m);assert st in (cp.OPTIMAL,cp.FEASIBLE)
 r=[s.value(x) for x in rank];v=s.value(A)
 assert sorted(r)==list(range(83))
 for j,rows in enumerate([a[2:],b[3:]]):
  for x,y in rows:assert (r[y]-r[43 if x is None else x])%83==(v+16*j)%83
 return dict(ranks=r,phase=v,sha=sha(json.dumps([r,v]).encode()))

if __name__=="__main__":
 p=Path(__file__)
 a=list(zip(D["E5"][33:66],D["W4"][34:67],strict=True))
 b=list(zip(D["E5"][66:81]+[None]+D["E5"][82:99],D["W4"][68:101],strict=True))
 assert options(a)==[0,1,2,33] and options(b)==[0,1,2,3,33]
 path=[a[12][::-1],b[23],b[4],a[3],b[31][::-1],b[15][::-1]]
 assert all(l[1]==r[0] for l,r in zip(path,path[1:]))
 predicted=path[0][0];assert path[-1][1] is None
 witness=locked(a,b)
 controls=[test(*plant(i)) for i in range(2144,2148)]
 assert all(t["status"]=="OPTIMAL" for t in controls)
 checks=[test(rows) for rows in [a,b]]
 assert all(t["status"]=="INFEASIBLE" for t in checks)
 report=dict(corpus=sha(C.read_bytes()),script=sha(p.read_bytes()),dependency=sha(p.with_name("clip_stutter.py").read_bytes()),
    coordinates="zero based raw E5[33:66) vs W4[34:67), E5[66:99) vs W4[68:101), E5[81] masked",
    path=path,conditional=predicted,observed=D["E5"][81],checks=checks,controls=controls,tail_only=witness)
 p.with_suffix('.json').write_text(json.dumps(report,indent=2))

