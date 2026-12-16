"""N2318. All coordinates zero-based, raw panels including headers."""
import sys,json,hashlib,string
from pathlib import Path
import numpy as np,numba as nb
src=Path(__file__).resolve()
sys.path.insert(0,str(src.parents[1]))
import eyes
C=eyes.load_corpus()
raw,coords=eyes.parse_transcription()
assert C==raw
M=2147483647
key=234899046
N=1000000
def sha(x):return hashlib.sha256(x).hexdigest()
@nb.njit
def deck(s):
 d=np.arange(83)
 for i in range(82,0,-1):
  s=s*16807%2147483647
  j=(i*s+1073741823)//2147483647
  d[i],d[j]=d[j],d[i]
 return d
known=src.with_name('amon_replay.json')
sol=json.loads(known.read_bytes())
real=deck(key)
assert sha(bytes(real.tolist()))==sol['deck_sha256']
pos=np.argsort(real)
idx=[];lines=[];xy={};original=[]
for name,values in C.items():
 for c,t in zip(values,coords[name]):
  for q,(r,u) in enumerate(t):
   xy[name,r,2*u+r%2]=len(idx)
   idx.append(3*pos[c]+q)
   original.append(c//(25,5,1)[q]%5)
for (name,r,x),i in sorted(xy.items()):
 if x<2:lines.append([])
 lines[-1].append(i)
diags=[(i,xy[name,r+1,x+h])for (name,r,x),i in xy.items()for h in (-1,1) if (name,r+1,x+h) in xy]
flat=np.array(sum(lines,[]));lens=np.array(list(map(len,lines)))
assert sorted(flat)==list(range(3108)) and len(lines)==86
idx=np.array(idx);diags=np.array(diags)
# Validate slot substitution independently by forward encryption of the recovered texts.
alphabet=dict(enumerate(string.ascii_lowercase[::-1]))
alphabet.update({26:'.',27:',',28:' ',33:'?'})
alphabet.update(enumerate(string.ascii_uppercase+string.digits,47))
lookup={c:i for i,c in alphabet.items()}
def check(s):
 for name,v in C.items():
  d=deck(s).tolist();out=[]
  for ch in sol['text'][name]:
   p=lookup[ch];out.append(d[p]);d.insert(p,d.pop())
   d[::2],d[1::2]=d[41:],d[:41]
  assert out==deck(s)[pos[v]].tolist()
for s in (1,key,1234567,M-1):check(s)
names='center up right down left horizontal_equal diagonal_equal longest_horizontal horizontal_triples facing_RL away_LR mirror_row center_triples'.split()
@nb.njit
def glyphs(s,idx):
 d=deck(s);digits=np.empty(249,np.int32)
 for i,x in enumerate(d):
  digits[3*i]=x//25;digits[3*i+1]=x//5%5;digits[3*i+2]=x%5
 return digits[idx]
@nb.njit
def measure(g,flat,lens,diags):
 z=np.zeros(13,np.int32);mir=(0,1,4,3,2)
 for x in g:z[x]+=1
 off=0
 for n in lens:
  run=0;a=-1
  for j in range(n):
   b=g[flat[off+j]]
   if b==a:run+=1;z[5]+=1
   else:run=1
   if run>z[7]:z[7]=run
   if run>=3:
    z[8]+=1
    if b==0:z[12]+=1
   if a==2 and b==4:z[9]+=1
   if a==4 and b==2:z[10]+=1
   if j<n//2 and b==mir[g[flat[off+n-1-j]]]:z[11]+=1
   a=b
  off+=n
 for i in range(len(diags)):
  if g[diags[i,0]]==g[diags[i,1]]:z[6]+=1
 return z
@nb.njit(parallel=True)
def batch(seeds,idx,flat,lens,diags):
 out=np.empty((len(seeds),13),np.int32)
 for i in nb.prange(len(seeds)):
  out[i]=measure(glyphs(seeds[i],idx),flat,lens,diags)
 return out
assert np.array_equal(glyphs(key,idx),original)
plant=measure(np.zeros(3108,np.int32),flat,lens,diags)
assert plant[5]==3108-86 and plant[6]==len(diags) and plant[7]==max(lens) and plant[12]==3108-172
rng=np.random.default_rng(2318)
seeds=rng.choice(M-2,N,replace=False)+1
seeds[seeds>=key]+=1
assert len(set(seeds))==N and key not in seeds
a=batch(seeds,idx,flat,lens,diags)
assert a[:,7].max()<plant[7]
obs=measure(glyphs(key,idx),flat,lens,diags)
out=dict(seed=key,deck_sha256=sol['deck_sha256'],n=N,rng='numpy PCG64 2318 distinct excluding real',sample_sha256=sha(seeds.astype('<i8').tobytes()),numpy=np.__version__,numba=nb.__version__,rows=len(lines),diagonals=len(diags),plant=plant.tolist(),hashes={v.name:sha(v.read_bytes()) for v in [src,known,eyes.ROOT/'data/corpus.json',eyes.ROOT/'data/raw/messages.txt',eyes.ROOT/'eyes.py']},metrics={})
for j,k in enumerate(names):
 v=a[:,j];x=int(obs[j]);lo=int((v<=x).sum());hi=int((v>=x).sum())
 p=min(1,2*(min(lo,hi)+1)/(N+1))
 out['metrics'][k]=dict(real=x,mean=float(v.mean()),interval=np.quantile(v,[.025,.975]).tolist(),le=lo,ge=hi,p=p,bonf=min(1,p*len(names)))
 print(k,x,round(v.mean(),2),np.quantile(v,[.025,.975]),lo,hi,round(p,6))
src.with_suffix('.json').write_text(json.dumps(out,indent=2))
