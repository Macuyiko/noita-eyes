"""N2319. Reverse actual historical formulas. No evidence of the Eyes call site."""
from pathlib import Path
import math,random,datetime as dt,json,hashlib
src=Path(__file__)
def sha(b):return hashlib.sha256(b).hexdigest()
M=2147483647;A=16807;I=pow(A,-1,M);U=2**32;L=1103515245;B=12345
key=234899046
ref=src.with_name('amon_replay.json')
sol=json.loads(ref.read_bytes())
def step(s):
 h=abs(s)//127773*(-1 if s<0 else 1);z=A*(s-h*127773)-2836*h
 return z+M if z<=0 else z
def verify(s,k):
 for _ in range(k):s=step(s)
 assert s==key
 d=list(range(83))
 for i in range(82,0,-1):
  s=step(s);j=int(i*(s*4.656612875e-10)+.5)
  d[i],d[j]=d[j],d[i]
 assert sha(bytes(d))==sol['deck_sha256']
def utc(t):return dt.datetime.fromtimestamp(t,dt.timezone.utc).isoformat()
def period(y):return 1420070400<=y<1609459200
def reverse(s,n):
 for i in range(n+1):
  yield i,s
  s=s*I%M
rows=[]
for i,s in reverse(key,82):
 verify(s,i)
 if i:verify(s-M,i)
 rows.append([i,s,utc(s)])
# Invert the desktop generator by one update. It returns the old state first.
desktop=(key-B)*pow(L,-1,U)%U
assert (desktop*L+B)%U==key
verify((desktop*L+B)%U,0)
def roots(y,offset):
 r={0}
 for i in range(32):
  r={v for t in r for v in (t,t+2**i) if (v*(v+offset)-y)%2**(i+1)==0}
 return sorted(r)
event={str(o):roots(key,o) for o in (0,1)}
for o in (0,1):
 for t in event[str(o)]:verify((t*(t+o))%U,0)
# Discrete logarithms. First advance from each documented default.
n=math.isqrt(M-1)+1
table={v:i for i,v in enumerate(pow(A,j,M) for j in range(n))}
assert all(pow(A,(M-1)//q,M)!=1 for q in (2,3,7,11,31,151,331))
def distance(s):
 v=key*pow(s,-1,M)%M;factor=pow(I,n,M)
 for j in range(n):
  if v in table:
   k=j*n+table[v];assert s*pow(A,k,M)%M==key
   verify(s*pow(A,k,M)%M,0)
   return k
  v=v*factor%M
defaults={s:distance(s) for s in (1,1234,1234567)}
first=next((k,s) for k,s in reverse(key,M-2) if s<=10000)
verify(first[1],first[0])
rng=random.Random(2319)
counts=[sum(period(t)for i,t in reverse(rng.randrange(1,M),9) if i)for _ in range(100000)]
out=dict(target=key,script=sha(src.read_bytes()),reference=sha(ref.read_bytes()),deck=sol['deck_sha256'],desktop_previous=[desktop,utc(desktop)],event_roots=event,default_distances=defaults,first_small=first,dates=[r for r in rows if period(r[1])],first10=rows[:10],controls=dict(n=len(counts),one=sum(c>=1 for c in counts),two=sum(c>=2 for c in counts)))
src.with_suffix('.json').write_text(json.dumps(out,indent=2))
print(out)

