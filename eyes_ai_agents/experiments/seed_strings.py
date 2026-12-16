"""N2320. Exact target only. Run with uv run --no-project --with numba python -B experiments/seed_strings.py"""
import re,csv,json,hashlib,os,io,struct,zlib,html,unicodedata
from pathlib import Path
import numpy as np,numba as nb
src=Path(__file__)
root=Path(r'C:\Users\Seppe\Desktop\eyes\assets_temp\noita-data')
assert root.is_dir()
ref=src.with_name('amon_replay.json')
sol=json.loads(ref.read_bytes());T=sol['seed'];assert T==234899046==((3584<<16)+18022)
def sha(b):return hashlib.sha256(b).hexdigest()
raw={};sizes={};hits=[];whole=0;tree=hashlib.sha256();coord=[]
def add(s,tag):
 if s and len(s)<=8192:raw.setdefault(s,tag)
def words(s):
 for w in re.findall(r'[^\W\d_][\w-]{1,99}',s):add(w,'word')
def stage(tag):sizes[tag]=len(raw)-sum(sizes.values())
for s in ('Noita|Nolla|Nolla Games|Petri|Petri Purho|gummikana|poro|Minä|Mina|Sampo|Lumikki|Kuu|Kolmisilmä|Kivi|Silmä|Silmät|Silma|Silmat|Silmäviestit|Salaisuus|Salaisuudet|Tieto|Totuus|Kulta|Jumala|Elämä|Onnellisuus|Alkemia|Rubedo|Emerald Tablet|Eye|Eyes|Eye message|Eye messages|The eyes|Eye puzzle|The secret|Secret|Secrets|Knowledge|Truth|Gold|Life|Happiness|God|Our God|Hands|Ears|What is more valuable|The knowledge|The knowledge to make gold|For the seekers of truest of knowledge|KnowledgeIsTheHi|WhoWouldntGiveEv|SecretsOfTheAllS|ThreeEyesAreWatc|ThreeEyesAreWatching|abcdefghijklmnopqrstuvwxyz|zyxwvutsrqponmlkjihgfedcba|0123456789|ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789').split('|'):
 for sep in (' ','','_','-'):add(s.replace(' ',sep),'phrase')
msgs=list(sol['text'].values())
for group in [msgs,[v[3:]for v in msgs]]:
 for g in [group,[v.strip()for v in group]]:
  for sep in ('',' ','\n','\r\n','\n\n'):
   add(sep.join(g),'joined');add(sep.join(g)+sep,'joined')
  for v in g:
   add(v,'message');words(v)
   for part in re.split(r'(?<=[.?]) ',v):add(part,'sentence')
stage('manual and solved')
def match(label,val,item,target=T):
 if val==target or (val&0x7fffffff)==target or val%2147483647==target or val-2**32+2147483647==target:
  hits.append([label,val,item])
def digest(b,item,target=T):
 h=hashlib.md5(b).digest()
 for end,chunk in [('first',h[:4]),('last',h[-4:])]:
  for order in ('little','big'):match('md5 '+end+' '+order,int.from_bytes(chunk,order),item,target)
digest(b'abc','plant',0x90015098);assert ['md5 first big',0x90015098,'plant'] in hits;hits.clear()
def fail(e):raise e
for folder,dirs,files in os.walk(root,onerror=fail):
 dirs[:]=sorted(d for d in dirs if d!='.git')
 for name in sorted(files):
  f=Path(folder)/name;p=f.relative_to(root).as_posix()
  if p in ('.gitignore','.gitattributes'):continue
  for s in (name,f.stem,p,'data/'+p):add(s,'path')
  b=f.read_bytes();tree.update(p.encode()+b'\0'+hashlib.sha256(b).digest());digest(b,'file '+p);whole+=1
  if f.suffix.lower() not in ('.lua','.xml','.txt','.csv','.frag','.vert','.bat'):continue
  try:t=b.decode('utf-8-sig')
  except UnicodeDecodeError:t=b.decode('latin1')
  if re.search(r'(?<!\d)18022(?!\d)',t):coord.append(p)
  if f.suffix=='.csv':
   for row in csv.reader(io.StringIO(t)):
    for field in row:add(field,'csv');words(field)
  for line in t.splitlines():
   add(line.strip(),'line')
   for s in re.findall(r'"([^"]*)"',line)+re.findall(r"'([^']*)'",line):
    add(s,'quoted');add(html.unescape(s),'unescaped')
   words(line)
stage('assets')
for s in list(raw):
 for v in (s.strip(),s.lower(),s.upper(),s.title(),unicodedata.normalize('NFC',s)):add(v,'variant')
stage('variants')
@nb.njit
def scan(data,off,target):
 out=np.zeros((len(off)-1,5),np.uint32)
 for i in range(len(off)-1):
  a=2166136261;b=5381;c=0
  for j in range(off[i],off[i+1]):
   x=int(data[j]);a=((a^x)*16777619)&4294967295;b=(b*33+x)&4294967295;c=(c*31+x)&4294967295
  out[i,0]=a;out[i,1]=b;out[i,2]=c
  for dep in (32,9):
   v=np.empty(dep,np.int64)
   for j in range(dep):v[j]=(4141+j)^(j-52149)
   p=0
   for j in range(off[i],off[i+1]):
    x=np.int64(data[j])
    if x>=128:x-=256
    y=x*x+1;v[p]+=y;step=v[(p+1)%dep]^y
    if step<=0:step=1-step
    p=(p+step)%dep
   for j in range(dep-8):
    equal=True
    for k in range(9):
     if abs(v[j+k])%94+32!=target[k]:equal=False;break
    if equal:out[i,3+(dep==9)]=j+1
 return out
def run(keys,target):
 off=np.cumsum([0]+[len(k) for k in keys])
 return scan(np.frombuffer(b''.join(keys),np.uint8),off,np.frombuffer(target,np.uint8))
def reference(data,dep):
 v=[(4141+j)^(j-52149)for j in range(dep)];p=0
 for x in data:
  y=min(x,256-x)**2+1;v[p]+=y;step=v[(p+1)%dep]^y
  p=(p+(1-step if step<=0 else step))%dep
 return bytes(abs(x)%94+32 for x in v)
for j,d in enumerate((32,9)):
 sample='Noita silmät'.encode()
 assert run([sample],reference(sample,d)[:9])[0,3+j]==1
assert run([b'abc'],b'234899046')[0,:3].tolist()==[0x1a47e90b,193485963,96354]
keys=sorted({s.encode() for s in raw})
h=hashlib.sha256()
for i,b in enumerate(keys):
 h.update(struct.pack('<I',len(b))+b)
 digest(b,i);match('crc32',zlib.crc32(b),i)
out=run(keys,str(T).encode())
for j,k in enumerate(['FNV1a','djb2','31']):
 for val in (T,T+2**31,T+2147483647,T+2147483649):
  for i in np.flatnonzero(out[:,j]==val):match(k,val,int(i))
for j in [3,4]:
 for i in np.flatnonzero(out[:,j]):hits.append(['checksum '+str(j),int(out[i,j]),int(i)])
for hit in hits:
 if type(hit[2])==int:hit[2]=keys[hit[2]].decode()
result=dict(seed=T,script=sha(src.read_bytes()),ref=sha(ref.read_bytes()),tree=tree.hexdigest(),files=whole,keys=h.hexdigest(),count=len(keys),sizes=sizes,grid_y_files=coord,hits=hits)
src.with_suffix('.json').write_text(json.dumps(result,indent=2))
print(result)
