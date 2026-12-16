from gap_bridge import *
from ortools.sat.python import cp_model
from fresh_inputs import policies,components
p=Path(__file__)
raw=p.with_name('orbit_open.json').read_bytes()
z=json.loads(raw)['key']
mandatory={6,41,47,68,5,10,17,48,57,62,64}
B={72,44,13,46,49,19,23}
colors=[int(t==2) if t!=3 else 2 for t in z['colors'][41:]]
def solve(data,start,mode,cap=90,plant=None):
 m=cp_model.CpModel()
 V=m.new_int_var
 n=len(colors)
 H=[i for i,t in enumerate(colors) if t!=2]
 place={};on={};flags=[];reads={};trie={};words={}
 for c in range(83):
  a=on[c]=m.new_bool_var('on');flags.append(a)
  j=place[c]=V(0,n+82,'j')
  m.add(j<n).only_enforce_if(a);m.add(j==n+c).only_enforce_if(a.Not())
  if c in mandatory:m.add(a==1)
  elif c in B or mode=='11':m.add(a==0)
  elif mode=='pinned':m.add(a==int(z['deck'].index(c)>=41))
  if plant:m.add(j==plant['loc'][c])
 m.add_all_different(list(place.values()))
 if mode!='11':m.add(sum(flags)==42)
 for k,seq in data.items():
  b=0;words[k]=[]
  for i in range(start,len(seq)):
   c=seq[i];key=tuple(seq[start:i+1]);sgn=(-1)**(i-start)
   if key not in trie:
    t=m.new_bool_var('t')
    nxt=V(-n*2,n*2,'phase')
    m.add(nxt==t-b)
    h=V(0,n-1,'h')
    if mode!='11' or c in mandatory:
     m.add(h==sgn*place[c]+b+n*V(-3,3,'wrap')).only_enforce_if(on[c])
     m.add_element(h,colors,t)
    trie[key]=(t,nxt,h)
   t,b,h=trie[key]
   if plant:m.add(t==plant['words'][k][i-start])
   reads[k,i]=h;words[k].append(t)
 if not plant:
  for x,y,*_ in policies(data)[1]:
   a=on[data[x[0]][x[1]]];b=on[data[y[0]][y[1]]]
   m.add(a==b);m.add(reads[x]==reads[y]).only_enforce_if(a)
   m.add(words[x[0]][x[1]-start]==words[y[0]][y[1]-start])
  for k,i in starts:
   m.add(words[k][i+3-start]==0)
   m.add(words[k][i+4-start]==1)
   m.add(words[k][i+6-start]==words['W1'][46-start])
 s=cp_model.CpSolver();s.parameters.max_time_in_seconds=cap;s.parameters.num_search_workers=8
 s.parameters.random_seed=2158
 status=s.solve(m);out=dict(mode=mode,start=start,status=s.status_name(status),branches=s.num_branches,wall=s.wall_time)
 print(out,flush=True)
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  q=dict(loc=[s.value(j) for j in place.values()],words={k:list(map(s.value,v)) for k,v in words.items()})
  audit(data,start,q,plant is None)
  out.update(key=q,sha=sha(json.dumps(q,sort_keys=True).encode()))
 return out
def audit(data,start,q,check):
 seen={};heads={};n=len(colors)
 assert len(set(q['loc']))==83
 for k,seq in data.items():
  deck=[-1]*n
  for c,i in enumerate(q['loc']):
   if i<n:deck[i]=c
  for i,t in enumerate(q['words'][k],start):
   c=seq[i];prefix=tuple(seq[start:i+1])
   assert seen.setdefault(prefix,t)==t
   if q['loc'][c]<n:
    x=deck.index(c);heads[k,i]=x;assert colors[x]==t
   deck=[deck[(t-j)%n] for j in range(n)]
 if check:
  for x,y,*_ in policies(data)[1]:assert heads.get(x)==heads.get(y)
def control():
 rng=random.Random(2158);d={};w={};loc=[i-41 if i>=41 else 42+c for c,i in enumerate(map(z['deck'].index,range(83)))]
 for k,seq in D.items():
  deck=z['deck'][:];d[k]=[];w[k]=[]
  for _ in seq:
   j=rng.choice([i for i,t in enumerate(z['colors']) if t<3])
   t=z['colors'][j]
   d[k].append(deck[j]);w[k].append(int(t==2))
   a=[0,1,25][t]
   deck=[deck[(a-i)%41] if i<41 else deck[41+(int(t==2)-i+41)%42] for i in range(83)]
 return solve(d,0,'pinned',plant=dict(loc=loc,words=w))
if __name__=='__main__':
 results=[control()];assert 'key' in results[0]
 for mode in ('11','pinned','free'):
  for h in (1,0):
   if any(r['mode']=='11' and r['start']==h and r['status']=='INFEASIBLE' for r in results):continue
   results.append(solve(D,h,mode))
   p.with_suffix('.json').write_text(json.dumps(dict(results=results,coordinates='raw zero based to end',script=sha(p.read_bytes()),corpus=sha(C.read_bytes()),dependency=sha(raw))))
