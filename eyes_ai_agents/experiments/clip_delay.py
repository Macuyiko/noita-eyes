from clip_stutter import *
A=D["E5"][33:99]
B=D["W4"][34:101]
J=33
import numpy as np,itertools
def blocks(t):
 return [list(range(l,h)) for l,h in ([(0,t),(t+1,J),(J,66)] if t<J else [(0,J),(J,t),(t+1,66)]) if h>l]
def pair(i):return (A[i],B[i+(i>=J)])
def words(g,k):
 for n in range(min(k,len(g))+1):
  if set(map(pair,g[:n]))&set(map(pair,g[n:])):continue
  for signs in itertools.product([-1,1],repeat=n):
   if any(signs[i-1]==signs[i+1]!=signs[i] and A[g[i-1]]!=A[g[i+1]] for i in range(1,n-1)):continue
   yield signs
def constraints(t,skip):
 g={}
 for i in range(66):
  if i==t or i in skip:continue
  x,y=pair(i)
  g.setdefault(x,[]).append((y,i,1));g.setdefault(y,[]).append((x,i,-1))
 eq=[];ne=[];done=set();maps={}
 for a in g:
  if a in done:continue
  q=[a];r={a:np.zeros(66,dtype=np.int16)}
  for x in q:
   for y,i,z in g[x]:
    v=r[x].copy();v[i]+=z
    if y not in r:r[y]=v;q.append(y)
    elif z==1 and np.any(r[y]!=v):eq.append(r[y]-v)
  done.update(q)
  maps.update({x:(a,v) for x,v in r.items()})
  ne.extend(v-w for v,w in itertools.combinations(r.values(),2))
 return np.array(eq,dtype=np.int16).reshape(-1,66),np.stack(ne),maps
def filter0(t,k,known=None):
 eq,ne,_=constraints(t,{i for g in blocks(t) for i in g[:k]})
 idx=np.arange(66)
 coeff=np.stack([np.ones(66,dtype=np.int16),idx>=J,idx>t],axis=1)
 if np.any(~(ne@coeff).any(axis=1)):return []
 u=sorted({(x-y)%83 for x in S for y in S})
 base=np.array(list(itertools.product(range(42),S,u)),dtype=np.int16)
 if known is not None:base=np.array([known],dtype=np.int16)
 base=base[((base@(eq@coeff).T)%83==0).all(axis=1)]
 ds=np.unique(ne@coeff,axis=0)
 return base[((base@ds.T)%83!=0).all(axis=1)]
def find(t,k,known=None):
 base=filter0(t,k,known)
 if not len(base):return
 eq,ne,maps=constraints(t,[])
 idx=np.arange(66)
 x=base@np.stack([np.ones(66,dtype=np.int16),idx>=J,idx>t])
 eq0=x@eq.T;ne0=x@ne.T
 gs=blocks(t)
 # Index phases by the residues required on cycles.
 table={}
 for j,r in enumerate(eq0):table.setdefault(tuple((-r)%83),[]).append(j)
 cuts=[list(words(g,k)) for g in gs]
 for ws in itertools.product(*cuts):
  e=np.zeros(66,dtype=np.int16)
  for g,w in zip(gs,ws):e[g[:len(w)]]=w
  key=tuple((eq@e)%83)
  if key not in table:continue
  extra=[]
  for g,w in zip(gs,ws):
   e[g[:len(w)]]=w
   for i in range(1,len(w)):
    l,r=maps[A[g[i-1]]],maps[A[g[i]]]
    if l[0]!=r[0]:continue
    if w[i]!=w[i-1]:extra.append((r[1]-l[1],[w[i-1]%83]))
    elif i+1<len(w) and w[i+1]==w[i]:extra.append((r[1]-l[1],S[1:]))
  valid=np.array(table[key])
  if not len(valid):continue
  for v,z in extra:
   valid=valid[np.isin(((x[valid]+e)@v)%83,z)]
   if not len(valid):break
  if len(valid):
   ids=valid[(((ne0[valid]+ne@e)%83)!=0).all(axis=1)]
   for j in ids:yield ws,base[j].tolist()
def certify(t,ws,b):
 assert t in (12,56) and b==[40,16,0]
 _,_,maps=constraints(t,[])
 delta=np.array([40+16*(i>=J) for i in range(66)])
 for g,w in zip(blocks(t),ws):
  if w:delta[g[:len(w)]]+=w
 assert list(delta[32:35])==[40,57,57]
 def diff(y):
  a,v=maps[34];c,u=maps[y];assert a==c
  return int(((u-v)@delta)%83)
 assert diff(21)==-17%83 and diff(20)==41
 # Nonzero error +1 twice forces h+1 a turn. West skips card 21.
 possible=[h for h in range(82) if h+1 in S and (diff(21)+h-56)%83<=h]
 assert possible==[81]
 # East cannot skip previous 55, which then has offset 82.
 assert 82-81+int(delta[32])==diff(20)
 assert pair(32)==(55,14) and B[33]==21 and A[33]==34

def controls():
 global A,B
 old=A,B
 rng=random.Random(2145);tested=[]
 for t in (0,12,32,33,39,56,65):
  c=rng.sample(range(83),83)
  table=rng.choices(S,k=82)
  for h in (0,15,66,81):table[h]=h+1
  d=rng.randrange(1,42)
  u=rng.choices(range(82),k=66)
  u[:6]=[15,66,0,66,15,4]
  v=u.copy();v[t]=(u[t]+3)%82
  change=(table[v[t]]-table[u[t]])%83
  v.insert(J,15)
  A=emit(c,table,c[82],u)[1:]
  B=emit(c,table,c[d],v,d)[1:]
  base=[d,16,change];ws=[]
  for g in blocks(t):
   e=[(c.index(pair(i)[1])-c.index(A[i])-d-16*(i>=J)-change*(i>t)+1)%83-1 for i in g]
   while e and not e[-1]:e.pop()
   assert len(e)<=7 and all(abs(x)==1 for x in e)
   ws.append(tuple(e))
  assert (tuple(ws),base) in find(t,7,base)
  tested.append((t,ws))
 A,B=old
 return tested
if __name__=="__main__":
 p=Path(__file__)
 controls_run=controls()
 results={}
 for t in range(66):
  rows=list(find(t,7))
  for ws,b in rows:certify(t,ws,b)
  if rows:results[t]=rows
 assert {t:len(v) for t,v in results.items()}=={12:12,56:11}
 out=dict(corpus=sha(C.read_bytes()),dependency=sha(p.with_name("clip_stutter.py").read_bytes()),script=sha(p.read_bytes()),
          coordinates="zero based raw E5[33:99) against W4[34:67)+[68:101), edit t relative to E5[33]",max_delay=7,
          positions=66,projected=results,physical=0,plants=controls_run)
 p.with_suffix('.json').write_text(json.dumps(out,indent=2))
 print(controls_run,results.keys())
