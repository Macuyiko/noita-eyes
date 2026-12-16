"""N2321 exact no-extra-draw SetRandomSeed preimages, integer coordinates only."""
import numpy as np,numba as nb,hashlib,json,re,random
from pathlib import Path
src=Path(__file__)
def sha(b):return hashlib.sha256(b).hexdigest()
ref=src.with_name('amon_replay.json');sol=json.loads(ref.read_bytes())
T=sol['seed'];M=2147483647;mask=2**32-1
root=Path(r'C:\Users\Seppe\Desktop\eyes\assets_temp\noita-data')
calls={};tree=hashlib.sha256()
for path in sorted(root.rglob('*.lua')):
 b=path.read_bytes();p=path.relative_to(root).as_posix()
 tree.update(p.encode()+b'\0'+hashlib.sha256(b).digest())
 for m in re.finditer(rb'\bSetRandomSeed\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)',b):
  calls.setdefault(tuple(map(int,m.groups())),[]).append([p,b[:m.start()].count(b'\n')+1])
print(calls,flush=True)
pairs=sorted(set(calls)|{(3584,18022)})
worlds=[0,1,1234,1234567,239847392,T]
def forward(w,x,y):
 z=w^0x93262e6f;x+=z%4096;y+=(z//4096)%4096
 a=x*134217727&mask
 b=int(y*134217727 if abs(y)>=102400 or abs(x)<=1 else (y*3483.328+a)*y)&mask
 c=w
 for p,q,r in [(13,8,13),(12,16,5),(3,10,15)]:
  a=((a-b-c)^(c>>p))&mask
  b=((b-c-a)^(a<<q))&mask
  c=((c-a-b)^(b>>r))&mask
 s=int(c/4294967295.0*2147483639.0+1)
 for _ in range(1+(w&3)):s=s*16807%M
 return s
assert forward(1,0,0)==275022572
s=forward(123456789,0,0)*16807%M
assert int(s*4.656612875e-10*100)+1==53 and int((s*16807%M)*4.656612875e-10*1000)+1==965
def reverse(t):
 out=[]
 for k in range(1,5):
  s=t*pow(16807,-k,M)%M
  mid=int((s-1)*mask/2147483639)
  v=[c for c in range(max(0,mid-3),min(2**32,mid+5)) if int(c/4294967295.0*2147483639.0+1)==s]
  assert v and v==list(range(min(v),max(v)+1))
  out.append([min(v),max(v)])
 return np.array(out,dtype=np.int64)
@nb.njit(inline='always')
def mix(w,x,y):
 z=w^0x93262e6f;x+=z&4095;y+=(z>>12)&4095
 a=(x*134217727)&mask
 b=(y*134217727 if abs(y)>=102400 or abs(x)<=1 else int((y*3483.328+float(a))*y))&mask
 c=w
 a=((a-b-c)^(c>>13))&mask
 b=((b-a-c)^(a<<8))&mask
 c=((c-a-b)^(b>>13))&mask
 a=((a-b-c)^(c>>12))&mask
 b=((b-a-c)^(a<<16))&mask
 c=((c-a-b)^(b>>5))&mask
 a=((a-b-c)^(c>>3))&mask
 b=((b-a-c)^(a<<10))&mask
 return ((c-a-b)^(b>>15))&mask
@nb.njit(parallel=True)
def scan(start,n,w,x,y,width,bounds):
 # width 0 scans worlds. Other modes scan a square from (x,y).
 step=1<<18
 rows=(n+step-1)//step
 out=np.full((rows,10),-1,dtype=np.int64)
 for j in nb.prange(rows):
  count=0
  for i in range(j*step,min(n,(j+1)*step)):
   ii=np.int64(i)+start
   if width==0:
    g=mix(ii,x,y);k=ii&3
   else:
    g=mix(w,x+ii//width,y+ii%width);k=w&3
   if bounds[k,0]<=g<=bounds[k,1]:
    if count<9:out[j,count]=ii
    count+=1
  out[j,9]=count
 return out
def run(start,n,w,x,y,width,t):
 o=scan(start,n,w,x,y,width,reverse(t))
 assert np.max(o[:,9])<=9
 v=[int(i) for i in o[:,:9].ravel() if i>=0]
 assert len(v)==o[:,9].sum()
 triples=[(w,x+i//width,y+i%width) if width else (i,x,y) for i in v]
 for a,b,c in triples:
  s=forward(a,b,c);assert s==t
  if t==T:
   d=list(range(83))
   for j in range(82,0,-1):
    s=s*16807%M;u=(j*s+M//2)//M;d[u],d[j]=d[j],d[u]
   assert sha(bytes(d))==sol['deck_sha256']
 return triples
rng=random.Random(2321)
for j in range(1000):
 w=rng.randrange(2**32);x=rng.randrange(-20000,20000);y=rng.randrange(-20000,20000)
 g=mix(w,x,y)
 assert int(g/mask*2147483639.0+1)*pow(16807,1+(w&3),M)%M==forward(w,x,y)
for w in (0,1,2,3,2147483647,2147483648,4294967295):
 x,y=-22,44
 assert (w,x,y) in run(w//2**18*2**18,2**18,0,x,y,0,forward(w,x,y))
 assert (w,x,y) in run(0,512**2,w,-256,-256,512,forward(w,x,y))
print('controls OK',reverse(T),flush=True)
results=[]
for x,y in pairs:
 hits=run(0,2**32,0,x,y,0,T);print((x,y),hits,flush=True);results+=hits
R=17920
for w in worlds:
 hits=run(0,(2*R)**2,w,-R,-R,2*R,T);print(w,hits,flush=True);results+=hits
out=dict(seed=T,deck=sol['deck_sha256'],source=sha(src.read_bytes()),ref=sha(ref.read_bytes()),lua=tree.hexdigest(),calls={str(k):v for k,v in calls.items()},pairs=pairs,worlds=worlds,R=R,ranges=reverse(T).tolist(),tests=len(pairs)*2**32+len(worlds)*(2*R)**2,hits=results)
src.with_suffix('.json').write_text(json.dumps(out,indent=2))
