from orbit_fork import *
from ortools.sat.python import cp_model
from fresh_inputs import components
p=Path(__file__)
raw=p.with_name('orbit_fork.json').read_bytes()
key=json.loads(raw)['key']
axes=key['axes']
R=[[((a-j)%41 if j<41 else 41+(b-(j-41))%42) for j in range(83)] for a,b in axes]
cells=sorted({x for e in edges for x in e}|{(k,s+i) for k,s in starts for i in range(12)})
cells=sorted(set(cells)|{(k,i) for k in ('E2','W1','E4','W4') for i in range(1,25 if k in ('E2','W1') else 21)})
def lab(x):return D[x[0]][x[1]]
B={72,44,13,46,49,19,23,67,40,42,16,21,26,4,37,66,60,32,14,81,8,15,78,2,1,55,9,59,18,3}
def solve():
 m=cp_model.CpModel()
 V=m.new_int_var
 def loc(c):return 0 if c in B else 1
 deck={c:V(0,40+loc(c),'d'+str(c)) for c in sorted(set(map(lab,cells)))}
 for j in (0,1):m.add_all_different([v for c,v in deck.items() if loc(c)==j])
 heads=[V(0,3,'h'+str(i)) for i in range(83)]
 for i in range(83):
  for t in range(3):m.add_forbidden_assignments([heads[i],heads[R[t][i]]],[(t,j) for j in range(3)])
 active=[]
 for h in heads:
  z=m.new_bool_var('active');m.add(h!=3).only_enforce_if(z);m.add(h==3).only_enforce_if(z.Not());active.append(z)
 m.add(sum(active)==37)
 words={};H={};T={}
 for k in ('E2','W1','E4','W4'):
  n=max(i for a,i in cells if a==k)+1
  seq=words[k]=[V(0,2,'t'+k+str(i)) for i in range(1,n)]
  coeff=[0,0]
  for i,t in enumerate(seq,1):
   x=k,i
   if x in cells:
    c=lab(x);j=loc(c);size=41+j
    h=H[x]=V(41*j,41*j+size-1,'read'+k+str(i))
    T[x]=t
    m.add(h==41*j+coeff[j]+(1 if i%2 else -1)*deck[c]+size*V(-1,1,'wrap'))
    m.add_element(h,heads,t)
   for j in range(2):
    a=V(0,25 if not j else 1,'axis')
    m.add_element(t,[v[j] for v in axes],a)
    b=V(0,40+j,'phase')
    m.add(b==a-coeff[j]+(41+j)*m.new_bool_var('carry'))
    coeff[j]=b
 for k,l,n in [('E2','W1',25),('E4','W4',21),('E2','E4',3)]:
  for i in range(1,n):m.add(T[k,i]==T[l,i]);m.add(H[k,i]==H[l,i])
 for x,y in edges:m.add(H[x]==H[y]);m.add(T[x]==T[y])
 for k,s in starts:
  for i in range(12):
   m.add(T[k,s+i]==key['words'][k][s+i-25])
 s=cp_model.CpSolver()
 s.parameters.max_time_in_seconds=90;s.parameters.num_search_workers=8
 s.parameters.random_seed=2157;s.parameters.log_search_progress=True
 status=s.solve(m);print(s.response_stats(),flush=True)
 if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return
 d={s.value(v)+41*loc(c):c for c,v in deck.items()};free=iter(sorted(set(range(83))-set(d.values())))
 result=dict(deck=[d[i] if i in d else next(free) for i in range(83)],colors=[s.value(x) for x in heads],words={k:[s.value(t) for t in v] for k,v in words.items()})
 return result
if __name__=='__main__':
 result=solve()
 if result:p.with_suffix('.json').write_text(json.dumps(dict(script=sha(p.read_bytes()),dependency=sha(raw),corpus=sha(C.read_bytes()),key=result,sha=sha(json.dumps(result,sort_keys=True).encode())),indent=2))
