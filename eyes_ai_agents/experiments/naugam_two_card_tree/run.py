"""Finite two-mark prefix-tree relaxation, not a full deck-key solver."""
import concurrent.futures,ctypes as C,functools,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
class Tree(C.Structure):
 _fields_=[(x,C.c_int)for x in ['p','d','s','k','n']]+[(x,C.POINTER(C.c_int))for x in ['offset','label','child']]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def tree(rows,param):
 children=[{}];paths=[]
 for row in rows:
  node=0;path=[]
  for c in row:
   if c not in children[node]:children[node][c]=len(children);children.append({})
   node=children[node][c];path.append(node)
  paths.append(path)
 offsets=[0];labels=[];targets=[]
 for family in children:
  for c,target in family.items():labels.append(c);targets.append(target)
  offsets.append(len(labels))
 arrays=[(C.c_int*len(v))(*v)for v in [offsets,labels,targets]];p,d,s,k=param;t=Tree(p,d,s,k,len(children),*arrays)
 t.keep=arrays;t.children=children;t.paths=paths;return t
def lib():
 l=C.CDLL(str(HERE/'project.dll'));l.now_ms.restype=C.c_uint64;l.maps_new.argtypes=[C.c_int]*4;l.maps_new.restype=C.c_void_p;l.maps_free.argtypes=[C.c_void_p]
 l.two.argtypes=[C.POINTER(Tree),C.c_void_p,C.c_int,C.c_int,C.POINTER(C.c_uint8),C.c_uint64];l.two.restype=C.c_int
 l.single.argtypes=[C.POINTER(Tree),C.c_int,C.POINTER(C.c_uint8)];l.single.restype=C.c_int;l.capacity.argtypes=[C.c_int,C.POINTER(C.c_int),C.c_int];l.capacity.restype=C.c_int;return l
def literal_move(a,b,h,param):
 p,d,s,k=param;positions=[a,b];partner=(h+d)%p
 return tuple(((partner if x==h else h if x==partner else x)+s)%p for x in positions)
def oracle(t,A,B):
 p,d,s,k=t.p,t.d,t.s,t.k
 @functools.lru_cache(None)
 def viable(node,a,b):
  choices=[]
  for c,child in t.children[node].items():
   heads=[a]if c==A and a<k else[b]if c==B and b<k else[]if c in [A,B]else[h for h in range(k)if h not in [a,b]]
   allowed=[h for h in heads if viable(child,*literal_move(a,b,h,(p,d,s,k)))];choices.append(allowed)
  return any(len(set(heads))==len(heads)for heads in itertools.product(*choices))
 return {a*p+b for a in range(p)for b in range(p)if a!=b and viable(0,a,b)}
def native(l,t,m,A,B,deadline=2**64-1):
 out=(C.c_uint8*((t.p*t.p+7)//8))();n=l.two(C.byref(t),m,A,B,out,deadline);return n,bytes(out)
def unpack(data,size):return {i for i in range(size)if data[i//8]>>(i%8)&1}
def preflight(l):
 begin=time.monotonic();rng=random.Random(827999);records=[];physical=0;valid=0
 assert l.capacity(37,(C.c_int*2)(2,2),2)==0 and l.capacity(37,(C.c_int*2)(2,4),2)==1
 for case in range(200):
  p=5 if case<100 else 7;param=(p,rng.randrange(p),rng.randrange(p),rng.randrange(1,p+1));rows=[[rng.randrange(p)for _ in range(rng.randrange(1,6))]for _ in range(rng.randrange(1,4))];t=tree(rows,param);m=l.maps_new(*param)
  try:n,bits=native(l,t,m,0,1)
  finally:l.maps_free(m)
  expected=oracle(t,0,1);assert n==len(expected)and unpack(bits,p*p)==expected
  if case<50 or 100<=case<110:
   for key in itertools.permutations(range(p)):
    physical+=1;okay=True
    for row in rows:
     deck=list(key)
     for c in row:
      h=deck.index(c)
      if h>=param[3]:okay=False;break
      j=(h+param[1])%p;deck[h],deck[j]=deck[j],deck[h];deck=deck[-param[2]:]+deck[:-param[2]]if param[2]else deck
     if not okay:break
    if okay:assert key.index(0)*p+key.index(1)in expected;valid+=1
  records.append(dict(rows=rows,param=param,relation=sorted(expected)))
 t=tree([[0,0]],(83,33,8,41));m=l.maps_new(83,33,8,41);n,_=native(l,t,m,0,1);l.maps_free(m);assert n==0
 save('preflight.json',dict(cases=records,physical_keys=physical,valid_physical_keys=valid,capacity_negative=True,double_negative=True,seconds=time.monotonic()-begin));print('PREFLIGHT PASS200trees',physical,'keys',flush=True)
def fresh(full):
 rng=random.Random(827000);key=rng.sample(range(83),83);t=tree(full,(83,33,8,41));states=[None]*t.n;states[0]=key;edge_values={};edge_heads={}
 for node,family in enumerate(t.children):
  heads=rng.sample(range(41),len(family))
  for(c,child),h in zip(family.items(),heads):
   deck=states[node].copy();edge_values[child]=deck[h];edge_heads[child]=h;j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];states[child]=deck[-8:]+deck[:-8]
 rows=[[edge_values[v]for v in path]for path in t.paths];inputs=[[edge_heads[v]for v in path]for path in t.paths];assert tree(rows,(83,33,8,41)).paths==t.paths
 return dict(seed=827000,key=key,inputs=inputs,rows=rows,key_sha256=digest(key),external=False)
def compute(l,name,rows,param,key=None):
 begin=time.monotonic();t=tree(rows,param);p=param[0];pairs=list(itertools.combinations(range(p),2));size=p*p;stride=(size+7)//8;m=l.maps_new(*param);single=[]
 for label in range(p):
  out=(C.c_uint8*((p+7)//8))();l.single(C.byref(t),label,out);single.append(int.from_bytes(bytes(out),'little'))
 data=bytearray(len(pairs)*stride);counts=[-1]*len(pairs);deadline=l.now_ms()+120000;progress=[0]*8
 def work(worker):
  for i in range(worker,len(pairs),8):
   A,B=pairs[i];n,bits=native(l,t,m,A,B,deadline)
   if n<0:return
   counts[i]=n;data[i*stride:(i+1)*stride]=bits;progress[worker]+=1
 with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
  jobs=[pool.submit(work,i)for i in range(8)]
  while jobs:
   done,pending=concurrent.futures.wait(jobs,timeout=20,return_when=concurrent.futures.FIRST_COMPLETED)
   for job in done:job.result()
   jobs=list(pending)
   if jobs:print(name,'completed',sum(progress),'/',len(pairs),round(time.monotonic()-begin,1),'s',flush=True)
 l.maps_free(m);complete=all(n>=0 for n in counts);extra=[];empty=[];source_pass=True
 positions={c:key.index(c)for c in range(p)}if key is not None else None
 for i,(A,B)in enumerate(pairs):
  if counts[i]<0:extra.append(None);continue
  allowed=unpack(data[i*stride:(i+1)*stride],size);baseline={a*p+b for a in range(p)for b in range(p)if a!=b and single[A]>>a&1 and single[B]>>b&1};assert allowed<=baseline
  extra.append(len(baseline)-len(allowed))
  if not allowed:empty.append([A,B])
  if positions is not None:source_pass&=(positions[A]*p+positions[B]in allowed)
 if positions is not None:assert source_pass and all(single[c]>>positions[c]&1 for c in range(p))
 (HERE/(name+'.bin')).write_bytes(data);rec=dict(name=name,param=param,rows=rows,rows_sha256=digest(rows),nodes=t.n,pairs=len(pairs),stride=stride,counts=counts,single=single,extra_forbidden=extra,empty_pairs=empty,complete=complete,source_true_pairs_pass=source_pass if positions is not None else None,seconds=time.monotonic()-begin,relations_sha256=sha(HERE/(name+'.bin')))
 save(name+'.json',rec);print(name,'complete',complete,'empty',len(empty),'extraPairs',sum(bool(x)for x in extra),'seconds',round(rec['seconds'],3),flush=True);return rec
def main():
 begin=time.monotonic();l=lib();preflight(l);corpus=json.loads((ROOT/'data/corpus.json').read_text());full=[corpus['full'][n]for n in corpus['names']];assert sum(map(len,full))==1036
 src0=json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_text());src1=fresh(full);sources=[dict(seed=src0['seed'],key=src0['key'],rows=src0['rows'],inputs=src0['inputs'],key_sha256=src0['key_sha256'],external=True),src1];save('sources.json',sources)
 controls=[];target={};gate=True
 for i,src in enumerate(sources):
  rec=compute(l,'source'+str(i),src['rows'],(83,33,8,41),src['key']);controls.append(rec)
  if not rec['complete']:gate=False;break
 if gate:
  for e in [0,1]:target[str(e)]=compute(l,'actual'+str(e),[r[e:]for r in full],(83,33,8,41))
 paths=[HERE/n for n in ['PLAN.md','project.c','project.dll','run.py','preflight.json','sources.json']]+[ROOT/'data/corpus.json',ROOT/'experiments/naugam_eager_cnf/source.json']
 save('result.json',dict(controls=controls,actual=target,gate=gate,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}));print('DONE',round(time.monotonic()-begin,3),flush=True)
if __name__=='__main__':main()
