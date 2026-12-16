from orbit_seed import *
from gap_bridge import starts
import itertools
p=Path(__file__)
def test(c,data,st):
 n=len(c)
 vals=[(-1)**s*(c.index(data[k][s])-c.index(data[k][s-6]))%n for k,s in st]
 # Direct enumeration at axis constants 0 and d. A common shift of both
 # constants cancels over six moves. An opposite phase flips all signs.
 valid=[]
 for d in range(n):
  reachable=set()
  for word in itertools.product((0,d),repeat=6):
   x=0
   for a in word:x=(a-x)%n
   reachable.add(x)
  assert reachable=={i*d%n for i in range(-3,4)}
  h=set.intersection(*[{(v+x)%n for x in reachable} for v in vals])
  if h:valid.append(d)
 return vals,valid
def planted(n,rng):
 d=rng.randrange(1,n);a=rng.randrange(n);h,j=rng.sample(range(n),2)
 root=rng.sample(range(n),n);data={};st=[]
 for k,s in enumerate([45,80,40,70]):
  # Same starting chart per copy; arbitrary preceding words of the
  # specified parity; align two fixed heads at the ends of the bridge.
  deck=root[:];out=[]
  for t in range(s+1):
   out.append(deck[h if t==s-6 else j])
   u=rng.choice([a,a+d]);deck=[deck[(u-x)%n] for x in range(n)]
  data[k]=out;st.append((k,s))
 vals,valid=test(root,data,st)
 assert d in valid
 return sha(json.dumps([n,d,a,h,j,root,data]).encode())
if __name__=='__main__':
 path=p.with_name('orbit_seed.json');res=json.loads(path.read_bytes())
 assert res['seeds']==[0,2**32]
 for f in [p.with_name('orbit_seed.py'),p.with_name('orbit_seed.c'),Path('data/corpus.json'),p.with_name('pair_seed_calendar.py')]:
  assert res['hashes'][f.name]==sha(f.read_bytes())
 results=[]
 for s,d,m,f,n,h in res['verified']:
  a=deck(s,d);assert sha(bytes(a))==h
  o=sorted(a,key=lambda x:(a.index(x)-a.index(64))*m%83)
  b=o[f:f+n];c=o[:f]+o[f+n:]
  def ds(ring,pairs):return [(ring.index(y)-ring.index(x))%len(ring) for x,y in pairs]
  A=ds(c,[(64,6),(41,57),(47,48),(68,17)])
  B=ds(b,[(49,13),(72,23),(44,19),(46,13)])
  assert len(set(A))==1 and len(set(B))==2 and B[0]!=B[3]
  assert all((D[k][i] in c)==(D[l][j] in c) for (k,i),(l,j) in edges)
  vals,valid=test(c,D,starts)
  assert not valid
  results.append(dict(s=s,inverse=d,m=m,f=f,n=n,chart=[b,c],vals=vals,steps=valid,first=A,second=B))
 rng=random.Random(2159);checks=[planted(n,rng) for n in range(11,77)]
 print([(z['s'],z['vals'],z['steps']) for z in results])
 p.with_suffix('.json').write_text(json.dumps(dict(results=results,controls=checks,script=sha(p.read_bytes()),dependency=sha(path.read_bytes()),corpus=sha(Path('data/corpus.json').read_bytes()),coordinates='raw zero based four starts minus six to start inclusive'),indent=1))
