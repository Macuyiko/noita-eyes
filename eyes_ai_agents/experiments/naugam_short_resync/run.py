"""Complete local state-coalescence pattern libraries, not a full key search."""
import collections,ctypes as C,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
class Witness(C.Structure):
 _fields_=[('code',C.c_uint32),('kind',C.c_int)]+[(n,C.c_uint8*4)for n in ['lh','rh','lr','rr']]
class Stats(C.Structure):
 _fields_=[(n,C.c_uint64)for n in ['words','classes','pairs']]+[(n,C.c_uint32)for n in ['maxclass','witnesses']]+[('patterns',C.c_uint32*3),('elapsed',C.c_uint64),('status',C.c_int)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def pattern(text):
 names={};digits=[]
 for x in text:
  if x not in names:names[x]=len(names)
  digits.append(names[x])
 return sum(x<<(3*i)for i,x in enumerate(digits))
def encrypt(word,key,param):
 p,d,s,k=param;deck=list(key);out=[]
 for h in word:
  assert 0<=h<k;out.append(deck[h]);j=(h+d)%p;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
 return out,deck
def library():
 lib=C.CDLL(str(HERE/'enumerate.dll'));lib.now_ms.restype=C.c_uint64
 arguments=[C.c_int]*5+[C.c_uint64]+[C.POINTER(C.c_uint8)]*3+[C.POINTER(Witness),C.POINTER(C.c_uint32),C.POINTER(Stats)]
 for name in ['produce','independent']:getattr(lib,name).argtypes=arguments;getattr(lib,name).restype=C.c_int
 return lib
def enumerate_native(lib,param,L,name,method):
 p,d,s,k=param;words=k**L;bitbytes=(1<<(6*L))//8;buffers=[(C.c_uint8*bitbytes)()for _ in range(3)];witnesses=(Witness*15000)();sizes=(C.c_uint32*words)();stats=Stats();begin=time.monotonic()
 status=getattr(lib,method)(p,d,s,k,L,lib.now_ms()+120000,*buffers,witnesses,sizes,C.byref(stats));assert status==stats.status==1,'incomplete native enumeration, no target admission'
 rec=dict(name=name,method=method,param=param,L=L,words=stats.words,classes=stats.classes,ordered_pairs=stats.pairs,maxclass=stats.maxclass,patterns=list(stats.patterns),class_histogram=dict(sorted(collections.Counter(sizes[:stats.classes]).items())),native_ms=stats.elapsed,seconds=time.monotonic()-begin,witnesses=[])
 assert stats.words==words and sum(int(n)*count for n,count in rec['class_histogram'].items())==words
 assert sum(int(n)**2*count for n,count in rec['class_histogram'].items())==stats.pairs
 for i in range(stats.witnesses):
  w=witnesses[i];rec['witnesses'].append(dict(code=w.code,kind=w.kind,lh=list(w.lh)[:L],rh=list(w.rh)[:L],lr=list(w.lr)[:L],rr=list(w.rr)[:L]))
 hashes=[]
 for label,buffer in zip(['any','rotation','nonrotation'],buffers):
  path=HERE/(name+'_'+label+'.bin');path.write_bytes(bytes(buffer));hashes.append(sha(path))
 rec['bitset_sha256']=hashes;save(name+'.json',rec);print(name,words,'words',rec['classes'],'classes','patterns',rec['patterns'],round(rec['seconds'],3),'s',flush=True);return rec
def expected(param,L):
 p,d,s,k=param;classes=collections.defaultdict(list);rotation=[(i-L*s)%p for i in range(p)]
 for word in itertools.product(range(k),repeat=L):
  ct,final=encrypt(word,range(p),param);classes[tuple(final)].append((word,ct))
 sets=[set(),set(),set()]
 for final,group in classes.items():
  kind=1 if list(final)==rotation else 2
  for a,b in itertools.product(group,repeat=2):code=pattern(a[1]+b[1]);sets[0].add(code);sets[kind].add(code)
 return sets,dict(sorted(collections.Counter(map(len,classes.values())).items()))
def bitset_codes(path):
 data=path.read_bytes();out=set()
 for byte,bits in enumerate(data):
  while bits:low=bits&-bits;out.add(byte*8+low.bit_length()-1);bits-=low
 return out
def match(a,b):return all(a[field]==b[field]for field in ['words','classes','ordered_pairs','maxclass','patterns','class_histogram','bitset_sha256'])
def validate_witnesses(rec):
 param=rec['param'];p,d,s,k=param;L=rec['L'];rng=random.Random(828999+L);rotation=[(i-L*s)%p for i in range(p)]
 for w in rec['witnesses']:
  left,lf=encrypt(w['lh'],range(p),param);right,rf=encrypt(w['rh'],range(p),param);assert left==w['lr']and right==w['rr']and lf==rf;assert pattern(left+right)==w['code']
  if w['kind']==1:assert lf==rotation
  if w['kind']==2:assert lf!=rotation
  key=rng.sample(range(p),p);x,xf=encrypt(w['lh'],key,param);y,yf=encrypt(w['rh'],key,param);assert xf==yf and pattern(x+y)==w['code']
def queries(records):
 corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];full=corpus['full'];assert sum(len(full[n])for n in names)==1036;out=[]
 support={r['L']:[bitset_codes(HERE/(r['name']+'_'+kind+'.bin'))for kind in ['any','rotation','nonrotation']]for r in records};witness={r['L']:{w['code']:w for w in r['witnesses']if w['kind']==0}for r in records}
 for external in [0,1]:
  for a,b in itertools.combinations(names,2):
   x,y=full[a][external:],full[b][external:];start=next(i for i,(u,v)in enumerate(zip(x,y))if u!=v)
   for L in [2,3,4]:
    left,right=x[start:start+L],y[start:start+L];assert len(left)==len(right)==L;code=pattern(left+right);flags=[code in s for s in support[L]];rejoin=0
    for u,v in zip(x[start+L:],y[start+L:]):
     if u!=v:break
     rejoin+=1
    rec=dict(a=a,b=b,external=external,start_raw=start+external,end_raw=start+external+L,L=L,left=left,right=right,pattern=code,possible=flags[0],rotation_possible=flags[1],nonrotation_possible=flags[2],following_literal_agreement=rejoin)
    if flags[0]:
     w=witness[L][code];assignment={}
     for slot,label in zip(w['lr']+w['rr'],left+right):assert assignment.setdefault(slot,label)==label
     assert len(set(assignment.values()))==len(assignment);free=iter(c for c in range(83)if c not in assignment.values());key=[assignment[i]if i in assignment else next(free)for i in range(83)]
     lc,lf=encrypt(w['lh'],key,(83,33,8,41));rc,rf=encrypt(w['rh'],key,(83,33,8,41));assert lc==left and rc==right and lf==rf
     rec['witness']=dict(entry_deck=key,key_sha256=digest(key),left_heads=w['lh'],right_heads=w['rh'],final_deck_sha256=digest(lf))
    out.append(rec)
 assert len(out)==216;save('queries.json',out);return out
def main():
 begin=time.monotonic();lib=library();tiny=[]
 for p,d,s,k in [(5,1,1,2),(7,2,1,3),(11,3,1,4)]:
  for L in [2,3,4]:
   a=enumerate_native(lib,(p,d,s,k),L,f'tiny{p}_{L}','produce');b=enumerate_native(lib,(p,d,s,k),L,f'tiny{p}_{L}_ind','independent');assert match(a,b);sets,hist=expected((p,d,s,k),L);assert a['class_histogram']==hist
   for mode,wanted in zip(['any','rotation','nonrotation'],sets):assert bitset_codes(HERE/(a['name']+'_'+mode+'.bin'))==wanted
   validate_witnesses(a);tiny.append(dict(param=[p,d,s,k],L=L,words=a['words'],patterns=a['patterns']))
 save('preflight.json',tiny);records=[]
 for L in [2,3,4]:
  a=enumerate_native(lib,(83,33,8,41),L,f'full{L}','produce');b=enumerate_native(lib,(83,33,8,41),L,f'full{L}_ind','independent');assert match(a,b);validate_witnesses(a);records.append(a)
 assert records[0]['classes']==1121 and records[0]['maxclass']==33
 q=queries(records);paths=[HERE/n for n in ['PLAN.md','types.h','produce.c','independent.c','enumerate.dll','run.py','preflight.json','queries.json']]+[ROOT/'data/corpus.json']
 save('result.json',dict(libraries=records,queries=len(q),seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}));print('DONE',round(time.monotonic()-begin,3),'s',flush=True)
if __name__=='__main__':main()
