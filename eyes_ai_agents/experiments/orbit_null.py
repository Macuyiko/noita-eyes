from orbit_echo_check import *
import orbit_echo_check
import itertools,time
from concurrent.futures import ProcessPoolExecutor
p=Path(__file__)
def orders():
 return list(finite_family())+[canonical([i*t%83 for i in range(83)]) for t in range(1,42)]
def init():
 global F
 F=orders()
# Equality of two lengths requires an attainable zero count difference.
# Test two intervals by subtracting their overlap before choosing free cells.
def possible(o,pairs,yes,no,mode):
 if mode=='one' and not ordered(o,pairs):return False
 arcs=[set(span(o,e)) for e in pairs]
 neq=[]
 for i,j in itertools.combinations(range(4),2):
  u=arcs[i]-arcs[j];v=arcs[j]-arcs[i]
  if len(u&yes)>len(v-no) or len(v&yes)>len(u-no):
   if mode=='one':return False
   neq.append((i,j))
 if mode=='outer':neq.append((0,3))
 return any(all(((mask>>i)^(mask>>j))&1 for i,j in neq) for mask in range(8))
def basic(o,side=None):
 m=cp_model.CpModel()
 yes=flat(A);no=bc
 if side==1:yes=yes|{16,42,26,67}
 if side==0:no=no|{16,42,26,67}
 arcs=[set(span(o,e)) for e in A+B+([] if side is None else EA if side else EB)]
 groups=Counter(tuple(c in a for a in arcs) for c in o if c not in yes|no)
 terms=[(bits,m.new_int_var(0,n,'')) for bits,n in groups.items()]
 v=[]
 for i,arc in enumerate(arcs):
  count=len(arc&yes)+sum(x for bits,x in terms if bits[i])
  v.append(count if i<4 or i>=8 and side else len(arc)-count)
 for i in [1,2,3]:m.add(v[i]==v[0])
 for i in [5,6]:
  t=m.new_bool_var('')
  m.add(v[i]==v[4]).only_enforce_if(t)
  m.add(v[i]==v[7]).only_enforce_if(t.Not())
 if side is not None:
  second=m.new_int_var(1,82,'') if side else v[8]
  for x in v[9:]:
   t=m.new_bool_var('')
   m.add(x==v[8]).only_enforce_if(t)
   m.add(x==second).only_enforce_if(t.Not())
 s=cp_model.CpSolver();s.parameters.num_search_workers=2;s.parameters.max_time_in_seconds=10
 code=s.solve(m);assert code in (cp_model.OPTIMAL,cp_model.FEASIBLE,cp_model.INFEASIBLE)
 if code==cp_model.INFEASIBLE:return False
 counts={bits:s.value(x) for bits,x in terms}
 sel=set(yes)
 for c in o:
  if c in yes|no:continue
  t=tuple(c in arc for arc in arcs)
  if counts[t]:sel.add(c);counts[t]-=1
 C=[x for x in o if x in sel];D0=[x for x in o if x not in sel]
 def ds(r,pairs):return [(r.index(y)-r.index(x))%len(r) for x,y in pairs]
 assert len(set(ds(C,A)))==1
 r=ds(D0,B);assert r[0]!=r[3] and set(r)=={r[0],r[3]}
 if side is not None:assert len(set(ds(C,EA) if side else ds(D0,EB)))<=1+side
 return C
def gate(o,side):
 a=flat(A);b=bc;e={16,42,26,67}
 if side is None:return possible(o,A,a,b,'one') and possible(o,B,b,a,'outer')
 if side:a=a|e
 else:b=b|e
 return possible(o,A,a,b,'one') and possible(o,B,b,a,'outer') and possible(o,EA if side else EB,a if side else b,b if side else a,'two' if side else 'one')
def run(job):
 name,i,perm=job
 passed=[];hits=[];n=0
 for j,order in enumerate(F):
  o=tuple(perm[x] for x in order)
  if not gate(o,None):continue
  n+=1
  if not basic(o):continue
  passed.append(j)
  for s in (0,1):
   if gate(o,s):
    a=basic(o,s)
    if a:hits.append((j,s,a))
 if name=='plant':assert any(j==i for j,s,a in hits)
 return dict(name=name,i=i,sha=sha(bytes(perm)),n=n,basic=passed,hits=hits)
if __name__=='__main__':
 init();rng=random.Random(2161);jobs=[('target',0,list(range(83)))]
 for name in ('global','lead'):
  for i in range(64):
   q=list(range(83))
   if name=='global':rng.shuffle(q)
   else:
    for j in range(0,83,25):
     z=q[j:j+25];rng.shuffle(z);q[j:j+25]=z
   jobs.append((name,i,q))
 for i,tag in enumerate(['open','echo_plant']*3):
  z,_=get(tag);o=z['deck'][:];idx=rng.randrange(len(F))
  q=[o[F[idx].index(c)] for c in range(83)]
  jobs.insert(0,('plant',idx,q))
 t=time.time();results=[]
 with ProcessPoolExecutor(max_workers=8,initializer=init) as pool:
  for i,result in enumerate(pool.map(run,jobs)):
   results.append(result)
   if i%10==0:print(i,round(time.time()-t,1),len(result['basic']),len(result['hits']),flush=True)
 for name in ('target','global','lead','plant'):
  r=[x for x in results if x['name']==name]
  print(name,len(r),Counter(len(x['hits']) for x in r),sorted(len(x['basic']) for x in r))
 p.with_suffix('.json').write_text(json.dumps(dict(results=results,order_sha=sha(json.dumps(F).encode()),script=sha(p.read_bytes()),dependency=sha(Path(orbit_echo_check.__file__).read_bytes()),corpus=sha(C.read_bytes()),seed=2161,coordinates='raw E2 45/80 W1 40/70 offsets [0,12)')))
