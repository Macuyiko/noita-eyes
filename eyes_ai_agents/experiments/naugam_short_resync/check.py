"""Independent library/coordinate/witness audit and CT-step inverse theorem."""
import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def code(text):
 digits=[]
 for i,x in enumerate(text):digits.append(digits[next(j for j in range(i)if text[j]==x)]if x in text[:i]else 1+max(digits,default=-1))
 return sum(v*8**i for i,v in enumerate(digits))
def symbols(path):
 raw=path.read_bytes();out=set()
 for i,b in enumerate(raw):
  for bit in range(8):
   if b>>bit&1:out.add(i*8+bit)
 return out
def literal(word,key,param):
 p,d,s,k=param;positions={card:i for i,card in enumerate(key)};out=[]
 for h in word:
  assert 0<=h<k;out.append(next(card for card,x in positions.items()if x==h));partner=(h+d)%p
  positions={card:((partner if x==h else h if x==partner else x)+s)%p for card,x in positions.items()}
 final=[None]*p
 for card,x in positions.items():final[x]=card
 return out,final
def inverse(ct,post,param):
 p,d,s,k=param;deck=post[s:]+post[:s]if s else list(post);j=deck.index(ct);h=(j-d)%p;assert h<k;deck[h],deck[j]=deck[j],deck[h];return deck,h
def restricted_growth(n):
 def visit(prefix):
  if len(prefix)==n:yield prefix;return
  for digit in range(max(prefix,default=-1)+2):yield from visit(prefix+[digit])
 yield from visit([])
def tiny(param,L):
 p,d,s,k=param;groups=collections.defaultdict(list);sets=[set(),set(),set()];rotation=[(j-L*s)%p for j in range(p)]
 for word in itertools.product(range(k),repeat=L):
  text,state=literal(word,range(p),param);groups[tuple(state)].append((word,text))
 for state,group in groups.items():
  which=1 if list(state)==rotation else 2
  for(_,left),(_,right)in itertools.product(group,repeat=2):pattern=code(left+right);sets[0].add(pattern);sets[which].add(pattern)
 return sets,dict(sorted(collections.Counter(map(len,groups.values())).items()))
def main():
 begin=time.monotonic();result=json.loads((HERE/'result.json').read_text());preflight=json.loads((HERE/'preflight.json').read_text());rng=random.Random(828999);witnesses=0;coding=0
 for n,bell in [(4,15),(6,203),(8,4140)]:
  seen=set()
  for pattern in restricted_growth(n):
   labels=rng.sample(range(83),max(pattern)+1);text=[labels[x]for x in pattern];c=code(text);assert c==sum(x*8**i for i,x in enumerate(pattern));seen.add(c);coding+=1
  assert len(seen)==bell
 for fixture in preflight:
  p,d,s,k=fixture['param'];L=fixture['L'];expected,hist=tiny((p,d,s,k),L)
  for suffix in ['', '_ind']:
   prefix=f'tiny{p}_{L}'+suffix;rec=json.loads((HERE/(prefix+'.json')).read_text());assert{int(n):c for n,c in rec['class_histogram'].items()}==hist
   for kind,patterns in zip(['any','rotation','nonrotation'],expected):assert symbols(HERE/(prefix+'_'+kind+'.bin'))==patterns
 tables={};lookups={}
 for rec in result['libraries']:
  L=rec['L'];other=json.loads((HERE/f'full{L}_ind.json').read_text());assert rec['words']==41**L
  for field in ['words','classes','ordered_pairs','maxclass','patterns','class_histogram','bitset_sha256']:assert rec[field]==other[field]
  hist={int(n):v for n,v in rec['class_histogram'].items()};assert sum(n*v for n,v in hist.items())==41**L and sum(n*n*v for n,v in hist.items())==rec['ordered_pairs']
  table=[];seen={0:set(),1:set(),2:set()};rotation=[(j-L*8)%83 for j in range(83)]
  for mode,h in zip(['any','rotation','nonrotation'],rec['bitset_sha256']):
   path=HERE/(rec['name']+'_'+mode+'.bin');assert sha(path)==h;assert path.read_bytes()==(HERE/f'full{L}_ind_{mode}.bin').read_bytes();table.append(symbols(path))
  for w in rec['witnesses']:
   x,xf=literal(w['lh'],range(83),(83,33,8,41));y,yf=literal(w['rh'],range(83),(83,33,8,41));assert x==w['lr']and y==w['rr']and xf==yf;assert code(x+y)==w['code'];assert w['code']not in seen[w['kind']];seen[w['kind']].add(w['code']);witnesses+=1
   if w['kind']==1:assert xf==rotation
   if w['kind']==2:assert xf!=rotation
   key=rng.sample(range(83),83);x,xf=literal(w['lh'],key,(83,33,8,41));y,yf=literal(w['rh'],key,(83,33,8,41));assert xf==yf and code(x+y)==w['code']
  assert all(seen[i]==table[i]for i in range(3));assert table[0]==table[1]|table[2];tables[L]=table;lookups[L]=rec
 # Independently reproduce the full two-head partition and its exact algebra.
 sets,hist=tiny((83,33,8,41),2);assert hist=={1:592,2:528,33:1};assert sets==tables[2]
 for a in range(33):assert literal([a,a+8],range(83),(83,33,8,41))[1]==[(j-16)%83 for j in range(83)]
 inverses=0
 for param in [(5,1,1,2),(7,2,1,3)]:
  p,d,s,k=param;images=collections.defaultdict(dict)
  for key in itertools.permutations(range(p)):
   for h in range(k):
    text,post=literal([h],key,param);original,head=inverse(text[0],post,param);assert original==list(key)and head==h;prior=images[text[0]].setdefault(tuple(post),key);assert prior==key;inverses+=1
 queries=json.loads((HERE/'queries.json').read_text());full=json.loads((ROOT/'data/corpus.json').read_text());expected=[];witnesskeys=0
 for external in [0,1]:
  for a,b in itertools.combinations(full['names'],2):
   x,y=full['full'][a][external:],full['full'][b][external:];start=next(i for i in range(min(len(x),len(y)))if x[i]!=y[i])
   for L in [2,3,4]:expected.append((a,b,external,start+external,L))
 assert len(queries)==len(expected)==216
 for q,(a,b,e,start,L)in zip(queries,expected,strict=True):
  assert(q['a'],q['b'],q['external'],q['start_raw'],q['L'])==(a,b,e,start,L);left,right=full['full'][a][start:start+L],full['full'][b][start:start+L];assert left==q['left']and right==q['right'];pattern=code(left+right);assert pattern==q['pattern']
  assert[q['possible'],q['rotation_possible'],q['nonrotation_possible']]==[pattern in t for t in tables[L]];agree=0
  for x,y in zip(full['full'][a][start+L:],full['full'][b][start+L:]):
   if x!=y:break
   agree+=1
  assert agree==q['following_literal_agreement']
  if q['possible']:
   w=q['witness'];assert digest(w['entry_deck'])==w['key_sha256'];x,xf=literal(w['left_heads'],w['entry_deck'],(83,33,8,41));y,yf=literal(w['right_heads'],w['entry_deck'],(83,33,8,41));assert x==left and y==right and xf==yf and digest(xf)==w['final_deck_sha256'];witnesskeys+=1
 supplementary=json.loads((HERE/'supplementary.json').read_text());c=code(supplementary['left']+supplementary['right']);assert supplementary['code']==c;assert list(supplementary['flags'].values())==[c in t for t in tables[4]]
 sw=supplementary['local_witness'];assert digest(sw['entry_deck'])==sw['key_sha256'];x,xf=literal(sw['left_heads'],sw['entry_deck'],(83,33,8,41));y,yf=literal(sw['right_heads'],sw['entry_deck'],(83,33,8,41));assert x==supplementary['left']and y==supplementary['right']and xf==yf and digest(xf)==sw['final_deck_sha256']
 triangle={(q['a'],q['b']):q for q in queries if q['external']==1 and q['start_raw']==25 and q['L']==4 and {q['a'],q['b']}<={'E1','W1','E2'}}
 assert len(triangle)==3 and triangle['E1','W1']['possible']and triangle['E1','E2']['possible']and not triangle['W1','E2']['possible']
 for p,h in result['hashes'].items():assert sha(ROOT/p)==h
 summary=[]
 for e in [0,1]:
  for L in [2,3,4]:
   subset=[q for q in queries if q['external']==e and q['L']==L];summary.append(dict(external=e,L=L,possible=sum(q['possible']for q in subset),rotation=sum(q['rotation_possible']for q in subset),nonrotation=sum(q['nonrotation_possible']for q in subset)))
 audit=dict(status='PASS',complete_native_libraries=6,tiny_native_libraries=18,pattern_coding_cases=coding,library_witnesses=witnesses,actual_queries=216,local_entry_deck_witnesses=witnesskeys,inverse_steps=inverses,query_summary=summary,supplementary=supplementary,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'produce.c',HERE/'independent.c',HERE/'types.h',HERE/'run.py',HERE/'check.py',HERE/'enumerate.dll',HERE/'queries.json',HERE/'supplementary.json',HERE/'result.json',ROOT/'data/corpus.json']})
 (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
