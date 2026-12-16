"""Independent complete CNF regeneration, semantic controls and proof audit."""
import collections,functools,hashlib,itertools,json,random,re,subprocess,time
from pathlib import Path
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def amo_clauses(inputs,aux):
 out=[[-inputs[0],aux[0]],[-inputs[-1],-aux[-1]]]
 for index in range(1,len(inputs)-1):out.extend([[-inputs[index],aux[index]],[-aux[index-1],aux[index]],[-inputs[index],-aux[index-1]]])
 return out
def amo_truth():
 pairs=positive=0
 for n in range(2,83):
  variables=list(range(1,n+1));aux=list(range(n+1,2*n));clauses=amo_clauses(variables,aux)
  with Solver(name='g3',bootstrap_with=clauses)as sat:
   for chosen in [-1]+list(range(n)):
    assert sat.solve(assumptions=[var if i==chosen else-var for i,var in enumerate(variables)]);positive+=1
   for a,b in itertools.combinations(variables,2):assert not sat.solve(assumptions=[a,b]);pairs+=1
 return dict(at_most_one_sizes=81,all_forced_pairs=pairs,all_zero_or_singleton_patterns=positive)
def normalize(clause):
 literals=set(clause)
 if any(-x in literals for x in literals):return None
 assert 0 not in literals;return tuple(sorted(literals,key=lambda x:(abs(x),x)))
def regenerate(meta):
 expected=collections.Counter();used=set();group=iter(meta['amos']);edge={(a,b):v for a,b,v in meta['edges']};p=meta['p'];bound=meta['bound']
 assert set(edge)=={(a,b)for a in range(p)for b in range(p)if a!=b}
 def register(items):
  for item in items:assert item not in used;used.add(item)
 register(edge.values())
 def add(clause):
  canonical=normalize(clause)
  if canonical is not None:expected[canonical]+=1
 def at_most(inputs):
  if len(inputs)<=1:return
  record=next(group);assert record['inputs']==inputs and len(record['aux'])==len(inputs)-1;register(record['aux'])
  for clause in amo_clauses(inputs,record['aux']):add(clause)
 for a in range(p):inputs=[edge[a,b]for b in range(p)if b!=a];add(inputs);at_most(inputs)
 for b in range(p):inputs=[edge[a,b]for a in range(p)if a!=b];add(inputs);at_most(inputs)
 for row,panel in zip(meta['rows'],meta['panels'],strict=True):
  n=len(row);starts=panel['starts'];ends=panel['ends'];assert[i for i,v in starts]==list(range(min(bound,n)+1));assert[i for i,v in ends]==list(range(max(0,n-bound),n+1));inc=collections.defaultdict(list);out=collections.defaultdict(list);expected_tiles=[]
  for i in range(n):
   if i+2<=n:expected_tiles.append((i,2,0,[[row[i],row[i+1]]]))
   if i+4<=n:
    a,b,c,d=row[i:i+4];expected_tiles.extend([(i,4,0,[[a,b],[c,d]]),(i,4,1,[[a,c],[b,d]]),(i,4,2,[[a,d],[b,c]])])
  assert len(panel['tiles'])==len(expected_tiles)
  for tile,(i,length,choice,pairs)in zip(panel['tiles'],expected_tiles,strict=True):
   assert(tile['start'],tile['length'],tile['choice'],tile['pairs'])==(i,length,choice,pairs);var=tile['var'];register([var]);inc[i+length].append(var);out[i].append(var)
   for a,b in pairs:add([-var,edge[a,b]]if a!=b else[-var])
  register([v for i,v in starts]+[v for i,v in ends])
  for i,v in starts:inc[i].append(v)
  for i,v in ends:out[i].append(v)
  add([v for i,v in starts]);at_most([v for i,v in starts]);add([v for i,v in ends]);at_most([v for i,v in ends])
  for i in range(n+1):
   at_most(inc[i]);at_most(out[i])
   for value in inc[i]:add([-value]+out[i])
   for value in out[i]:add([-value]+inc[i])
 assert next(group,None)is None and used==set(range(1,meta['variables']+1));assert sum(expected.values())==meta['clauses'];return expected
def file_clauses(path):
 clauses=[]
 with path.open()as stream:
  header=next(stream).split();assert header[:2]==['p','cnf']
  for line in stream:
   numbers=list(map(int,line.split()));assert numbers[-1]==0;clause=numbers[:-1];assert len(set(clause))==len(clause)and not any(-x in clause for x in clause);clauses.append(clause)
 assert len(clauses)==int(header[3])and max(abs(v)for c in clauses for v in c)==int(header[2]);return clauses
def parse_truth(path,n):
 truth=bytearray(n+1);covered=set()
 for line in path.read_text().splitlines():
  if not line.startswith('v '):continue
  for v in map(int,line.split()[1:]):
   if v:assert abs(v)not in covered;covered.add(abs(v));truth[abs(v)]=v>0
 assert covered==set(range(1,n+1));return truth
def all_satisfied(clauses,truth):return all(any(bool(truth[abs(v)])==(v>0)for v in clause)for clause in clauses)
def decode(meta,truth):
 P={a:b for a,b,v in meta['edges']if truth[v]};assert set(P)==set(range(meta['p']))and len(set(P.values()))==meta['p']and all(a!=b for a,b in P.items());paths=[]
 for row,panel in zip(meta['rows'],meta['panels'],strict=True):
  starts=[i for i,v in panel['starts']if truth[v]];ends=[i for i,v in panel['ends']if truth[v]];assert len(starts)==len(ends)==1;start,end=starts[0],ends[0];selected=[t for t in panel['tiles']if truth[t['var']]];selected.sort(key=lambda t:t['start']);position=start
  for tile in selected:
   assert tile['start']==position and tile['length']in[2,4];assert all(P[a]==b for a,b in tile['pairs']);position+=tile['length']
  assert position==end;paths.append(dict(prefix=start,end=end,suffix=len(row)-end,tiles=selected))
 return dict(P={str(a):b for a,b in P.items()},paths=paths)
def logical(rows,P,bound):
 for row in rows:
  @functools.lru_cache(None)
  def path(i):
   if len(row)-bound<=i<=len(row):return True
   if i+2<=len(row)and P[row[i]]==row[i+1]and path(i+2):return True
   if i+4<=len(row):
    a,b,c,d=row[i:i+4];ok=(P[a]==b and P[c]==d)or(P[a]==c and P[b]==d)or(P[a]==d and P[b]==c)
    if ok and path(i+4):return True
   return False
  if not any(path(i)for i in range(bound+1)):return False
 return True
def literal(word,key):
 deck=list(key);out=[]
 for h in word:assert 0<=h<41;out.append(deck[h]);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
 return out,deck
def source_check(src,full):
 rng=random.Random(src['seed']);key=rng.sample(range(83),83);assert key==src['key']and digest(key)==src['key_sha256'];dictionary=src['dictionary'];assert len(dictionary)==len(set(map(tuple,dictionary)))==37
 cross=[[a,b+8,a+16,b+24]for a in range(25)for b in range(17)if a!=b];nested=[[a,b+8,b+16,a+24]for a in range(17)for b in range(25)if a!=b]
 expected=cross[:19]+nested[:18]if src['mode']=='four'else[[a,a+8]for a in range(12)]+cross[:13]+nested[:12];assert dictionary==expected
 for macro in dictionary:assert literal(macro,range(83))[1]==[(i-8*len(macro))%83 for i in range(83)]
 for index,(raw,row,layout)in enumerate(zip(full,src['rows'],src['layout'],strict=True)):
  prefix=index%4;length=len(raw)-prefix;suffix=length%(4 if src['mode']=='four'else 2);target=length-suffix;word=[];letters=[];tiles=[]
  while len(word)<target:
   options=list(range(37))if target-len(word)>=4 else[i for i,w in enumerate(dictionary)if len(w)==2];letter=rng.choice(options);letters.append(letter);macro=dictionary[letter];tiles.append([prefix+len(word),len(macro)]);word.extend(macro)
  word.extend(rng.randrange(41)for _ in range(suffix));assert word==src['heads'][index]and letters==src['letters'][index];assert layout==dict(prefix=prefix,end=prefix+target,suffix=suffix,tiles=tiles)
  body,_=literal(word,key);assert row==[(body[0]+j)%83 for j in range(prefix,0,-1)]+body and len(row)==len(raw)
 P={str(a):key[(key.index(a)+33)%83]for a in range(83)};assert src['P']==P
def known(meta,src):
 truth=bytearray(meta['variables']+1);P={int(a):b for a,b in src['P'].items()}
 for a,b,v in meta['edges']:truth[v]=P[a]==b
 for panel,layout in zip(meta['panels'],src['layout'],strict=True):
  for i,v in panel['starts']:truth[v]=i==layout['prefix']
  for i,v in panel['ends']:truth[v]=i==layout['end']
  for start,length in layout['tiles']:
   options=[t for t in panel['tiles']if t['start']==start and t['length']==length and all(P[a]==b for a,b in t['pairs'])];assert options;truth[options[0]['var']]=1
 for group in meta['amos']:
  for i,var in enumerate(group['aux']):truth[var]=any(truth[v]for v in group['inputs'][:i+1])
 return truth
def identity_check():
 proof=json.loads((HERE/'identity_proof.json').read_text());assert proof['complete']and proof['words']==83**4 and proof['identities']==20335 and proof['nodouble']==20086 and not proof['bad_pair']and not proof['bad_formula'];count=0
 for p in [5,7,11,83]:
  candidates=set()
  for a,b in itertools.product(range(p),repeat=2):
   candidates.add((a,a,b,b));candidates.add((a,b,b,a))
   if a!=b and(a+1)%p!=b and(b+1)%p!=a:candidates.add((a,b,a,b))
  assert len(candidates)==3*p*p-4*p
  for word in candidates:
   positions={c:c for c in range(p)};text=[]
   for edge in word:
    text.append(next(c for c,x in positions.items()if x==edge));other=(edge+1)%p;positions={c:other if x==edge else edge if x==other else x for c,x in positions.items()}
   assert all(c==x for c,x in positions.items());count+=1
   if all(a!=b for a,b in zip(text,text[1:])):
    a,b,c,d=text;assert((a+1)%p==b and(c+1)%p==d)or((a+1)%p==c and(b+1)%p==d)or((a+1)%p==d and(b+1)%p==c)
 return count
def main():
 begin=time.monotonic();result=json.loads((HERE/'result.json').read_text());construction=json.loads((HERE/'construction.json').read_text());small=json.loads((HERE/'logic_preflight.json').read_text());sources=json.loads((HERE/'sources.json').read_text());corpus=json.loads((ROOT/'data/corpus.json').read_text());full=[corpus['full'][n]for n in corpus['names']];assert sum(map(len,full))==1036;amo=amo_truth();identities=identity_check()
 for fixture in small:
  p=fixture['p'];permutations=[P for P in itertools.permutations(range(p))if all(a!=b for a,b in enumerate(P))];assert fixture['sat']==any(logical(fixture['rows'],P,fixture['bound'])for P in permutations)
 checked=0
 for i,src in enumerate(sources):
  source_check(src,full);name='source'+str(i);meta=json.loads((HERE/(name+'_meta.json')).read_text());assert meta['rows']==src['rows']and meta['p']==83 and meta['bound']==3;clauses=file_clauses(HERE/(name+'.cnf'));assert collections.Counter(map(normalize,clauses))==regenerate(meta);truth=known(meta,src);assert all_satisfied(clauses,truth);assert hashlib.sha256(truth).hexdigest()==construction['controls'][i]['truth_sha256'];checked+=len(clauses)
  native=result['controls'][i];assert native['status']=='SATISFIABLE'and native['exit_code']==10;assert native['model_sha256']==sha(HERE/(name+'.cnf'));model=parse_truth(HERE/(name+'.log'),meta['variables']);assert all_satisfied(clauses,model);assert decode(meta,model)==native['decoded'];checked+=len(clauses)
 meta=json.loads((HERE/'actual_meta.json').read_text());assert meta['rows']==full and meta['p']==83 and meta['bound']==3;clauses=file_clauses(HERE/'actual.cnf');assert collections.Counter(map(normalize,clauses))==regenerate(meta);checked+=len(clauses)
 native=result['actual'];assert native['status']=='UNSATISFIABLE'and native['exit_code']==20 and native['proof_check']['verified']and native['proof_check']['exit_code']==0;assert native['model_sha256']==sha(HERE/'actual.cnf')and native['proof_sha256']==sha(HERE/'actual.drat')
 checker=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe';args=[str(checker),str(HERE/'actual.cnf'),str(HERE/'actual.drat'),'-t','60'];start=time.monotonic()
 with(HERE/'actual_audit_proof.log').open('w')as log:proof=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=90)
 assert proof.returncode==0 and re.search(r'^s VERIFIED\s*$',(HERE/'actual_audit_proof.log').read_text(),re.M);proof_seconds=time.monotonic()-start
 for r in result['controls']+[native]:
  assert not r['external_stop']and not r['container']['State']['Running']and not r['container']['State']['OOMKilled'];assert r['container']['HostConfig']['NanoCpus']==1000000000 and r['container']['HostConfig']['Memory']==32*1024**3
  assert '--time=60'in r['args']and '--no-binary'in r['args'];assert sha(HERE/(r['name']+'.log'))==r['log_sha256'];assert sha(HERE/(r['name']+'.drat'))==r['proof_sha256']
 for p,h in result['hashes'].items():assert sha(ROOT/p)==h
 assert result['gate']and result['exclusion'];audit=dict(status='PASS',amo_semantics=amo,identity_words_physically_replayed=identities,logic_cases=len(small),complete_cnf_regenerations=3,clauses_regenerated_or_validated=checked,source_known_assignments=2,source_native_models=2,actual_status='UNSATISFIABLE',proof_verified=True,proof_check_seconds=proof_seconds,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'identity.c',HERE/'identity.dll',HERE/'identity_proof.json',HERE/'encode.py',HERE/'preflight.py',HERE/'run.py',HERE/'check.py',HERE/'result.json',HERE/'actual.cnf',HERE/'actual_meta.json',HERE/'actual.drat',HERE/'actual_audit_proof.log',ROOT/'data/corpus.json',checker]})
 (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
