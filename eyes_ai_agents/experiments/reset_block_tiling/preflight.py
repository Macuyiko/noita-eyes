import ctypes as C,functools,itertools,json,random,time
from pysat.solvers import Solver
import encode as E
HERE=E.HERE;ROOT=E.ROOT
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
class IdentityResult(C.Structure):
 _fields_=[(n,C.c_uint64)for n in ['words','identities','nodouble','bad_formula','bad_pair','elapsed']]+[('complete',C.c_int)]
def identity_preflight():
 dll=C.CDLL(str(HERE/'identity.dll'));dll.verify_identity.argtypes=[C.c_int,C.POINTER(IdentityResult)];result=IdentityResult();assert dll.verify_identity(83,C.byref(result))==1
 record={n:getattr(result,n)for n,t in IdentityResult._fields_};assert record['words']==83**4 and record['identities']==20335 and record['nodouble']==20086
 checks=[]
 for p in [5,7,11,83]:
  structural=set()
  for a,b in itertools.product(range(p),repeat=2):
   structural.add((a,a,b,b));structural.add((a,b,b,a))
   if a!=b and(a+1)%p!=b and(b+1)%p!=a:structural.add((a,b,a,b))
  candidates=itertools.product(range(p),repeat=4)if p<83 else sorted(structural);identities=nodouble=0
  for word in candidates:
   deck=list(range(p));text=[]
   for edge in word:text.append(deck[edge]);j=(edge+1)%p;deck[edge],deck[j]=deck[j],deck[edge]
   identity=deck==list(range(p));assert identity==(word in structural)
   if identity:
    identities+=1
    if all(x!=y for x,y in zip(text,text[1:])):
     nodouble+=1;a,b,c,d=text;assert((a+1)%p==b and(c+1)%p==d)or((a+1)%p==c and(b+1)%p==d)or((a+1)%p==d and(b+1)%p==c)
  assert identities==len(structural)==3*p*p-4*p;checks.append(dict(p=p,identities=identities,nodouble=nodouble,full_edge_word_enumeration=p<83))
 assert checks[-1]['nodouble']==record['nodouble'];record['independent_structural_checks']=checks;save('identity_proof.json',record);return record
def accepts(row,P,bound):
 reachable=set(range(bound+1));n=len(row)
 for i in range(n):
  if i not in reachable:continue
  if i+2<=n and P[row[i]]==row[i+1]:reachable.add(i+2)
  if i+4<=n:
   a,b,c,d=row[i:i+4]
   if(P[a]==b and P[c]==d)or(P[a]==c and P[b]==d)or(P[a]==d and P[b]==c):reachable.add(i+4)
 return bool(reachable&set(range(n-bound,n+1)))
def logic_preflight():
 rng=random.Random(830999);records=[]
 for case in range(120):
  p=3 if case<48 else 4 if case<96 else 5;bound=case%2;rows=[]
  for _ in range(rng.randrange(2,4)):
   row=[rng.randrange(p)]
   for _ in range(rng.randrange(8,13)-1):row.append(rng.choice([x for x in range(p)if x!=row[-1]]))
   rows.append(row)
  permutations=[P for P in itertools.permutations(range(p))if all(a!=b for a,b in enumerate(P))];expected=any(all(accepts(row,P,bound)for row in rows)for P in permutations);f,meta=E.build(rows,p,bound)
  with Solver(name='g3',bootstrap_with=f.clauses)as solver:
   actual=solver.solve();assert actual==expected
   if actual:
    truth=bytearray(f.variables+1)
    for lit in solver.get_model():truth[abs(lit)]=lit>0
    assert E.satisfied(f.clauses,truth);E.decode(meta,truth)
  records.append(dict(rows=rows,p=p,bound=bound,sat=actual,variables=f.variables,clauses=len(f.clauses)))
 save('logic_preflight.json',records);return records
def macro_dictionary(mode):
 cross=[[a,b+8,a+16,b+24]for a in range(25)for b in range(17)if a!=b]
 nested=[[a,b+8,b+16,a+24]for a in range(17)for b in range(25)if a!=b]
 return cross[:19]+nested[:18]if mode=='four'else[[a,a+8]for a in range(12)]+cross[:13]+nested[:12]
def source(full,seed,mode):
 rng=random.Random(seed);key=rng.sample(range(83),83);dictionary=macro_dictionary(mode);rows=[];heads=[];layout=[];plaintext=[];assert len(dictionary)==37 and len({tuple(w)for w in dictionary})==37
 for index,raw in enumerate(full):
  prefix=index%4;remaining=len(raw)-prefix;suffix=remaining%(4 if mode=='four' else 2);target=remaining-suffix;word=[];tiles=[];letters=[]
  while len(word)<target:
   choices=list(range(37))if target-len(word)>=4 else[i for i,w in enumerate(dictionary)if len(w)==2];assert choices;letter=rng.choice(choices);macro=dictionary[letter];tiles.append([prefix+len(word),len(macro)]);letters.append(letter);word.extend(macro)
  word.extend(rng.randrange(41)for _ in range(suffix));deck=key.copy();out=[]
  for h in word:
   out.append(deck[h]);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
  header=[(out[0]+j)%83 for j in range(prefix,0,-1)];row=header+out;assert len(row)==len(raw)and all(a!=b for a,b in zip(row,row[1:]));rows.append(row);heads.append(word);plaintext.append(letters);layout.append(dict(prefix=prefix,end=prefix+target,suffix=suffix,tiles=tiles))
 P={a:key[(key.index(a)+33)%83]for a in range(83)}
 return dict(seed=seed,mode=mode,key=key,key_sha256=E.digest(key),dictionary=dictionary,rows=rows,heads=heads,letters=plaintext,layout=layout,P=P)
def main():
 begin=time.monotonic();proof=identity_preflight();small=logic_preflight();print('PREFLIGHT PASS47m edge words/120logic cases',flush=True)
 full=json.loads((ROOT/'data/corpus.json').read_text());rows=[full['full'][n]for n in full['names']];assert sum(map(len,rows))==1036;sources=[source(rows,830000,'four'),source(rows,830001,'mixed')];save('sources.json',sources);controls=[]
 for i,src in enumerate(sources):
  f,meta=E.build(src['rows'],name='source'+str(i));truth=E.known(meta,src);assert E.satisfied(f.clauses,truth);decoded=E.decode(meta,truth)
  rec=dict(variables=f.variables,clauses=len(f.clauses),cnf_sha256=E.sha(HERE/('source'+str(i)+'.cnf')),truth_sha256=__import__('hashlib').sha256(truth).hexdigest());controls.append(rec);print('FULL KNOWN source',i,rec['variables'],rec['clauses'],flush=True)
 f,meta=E.build(rows,name='actual');save('construction.json',dict(identity=proof,controls=controls,actual=dict(variables=f.variables,clauses=len(f.clauses),cnf_sha256=E.sha(HERE/'actual.cnf')),seconds=time.monotonic()-begin));print('CONSTRUCTION DONE',f.variables,len(f.clauses),round(time.monotonic()-begin,3),flush=True)
if __name__=='__main__':main()
