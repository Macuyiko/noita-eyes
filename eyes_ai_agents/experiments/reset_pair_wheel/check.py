"""Independent map-extension, raw-certificate and literal-source audit."""
import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def pairs(row,panel,phase):return [(panel,i,row[i],row[i+1])for i in range(phase,len(row)-1,2)]
def possible(items,p=83):
 links={(a,b)for panel,start,a,b in items};out=collections.defaultdict(set);incoming=collections.defaultdict(set)
 for a,b in links:out[a].add(b);incoming[b].add(a)
 if any(len(s)>1 for s in out.values())or any(len(s)>1 for s in incoming.values()):return False
 parent=list(range(p));sizes=[1]*p
 def root(x):
  while x!=parent[x]:x=parent[x]
  return x
 for a,b in sorted(links):
  x,y=root(a),root(b)
  if x==y:
   if sizes[x]<p:return False
  else:parent[x]=y;sizes[y]+=sizes[x]
 return True
def certificate(rec,rows,phases):
 if rec['possible']:return
 edges=[]
 for e in rec['certificate']:
  panel,i,a,b=e['panel'],e['start'],e['a'],e['b'];assert i>=phases[panel]and(i-phases[panel])%2==0 and i+1<len(rows[panel]);assert rows[panel][i:i+2]==[a,b];edges.append((a,b))
 if rec['kind']=='outgoing':assert len(edges)==2 and edges[0][0]==edges[1][0]and edges[0][1]!=edges[1][1]
 elif rec['kind']=='incoming':assert len(edges)==2 and edges[0][1]==edges[1][1]and edges[0][0]!=edges[1][0]
 else:
  assert rec['kind']=='short_cycle'and 0<len(edges)<83;assert len(set(a for a,b in edges))==len(edges);assert all(b==edges[(j+1)%len(edges)][0]for j,(a,b)in enumerate(edges))
def screen(rec,rows):
 assert len(rec['local'])==18 and len(rec['global_cases'])==512;local=global_=0;certs=0
 for item,(panel,phase)in zip(rec['local'],itertools.product(range(9),range(2)),strict=True):
  assert(item['panel'],item['phase'])==(panel,phase);items=pairs(rows[panel],panel,phase);truth=possible(items);assert truth==item['check']['possible'];local+=truth
  covered={v for _,i,_,_ in items for v in [i,i+1]};assert item['pairs']==len(items)and item['unpaired']==[i for i in range(len(rows[panel]))if i not in covered]
  if not truth:certificate(item['check'],rows,{panel:phase});certs+=1
 for item,phases in zip(rec['global_cases'],itertools.product([0,1],repeat=9),strict=True):
  assert item['phases']==list(phases);items=[q for panel,(row,phase)in enumerate(zip(rows,phases))for q in pairs(row,panel,phase)];truth=possible(items);assert truth==item['check']['possible'];global_+=truth
  if not truth:certificate(item['check'],rows,phases);certs+=1
 assert rec['local_survivors']==local and rec['global_survivors']==global_;return certs
def replay_source(src,full):
 p,d,s,k=src['param'];rng=random.Random(src['seed']);key=rng.sample(range(p),p);assert key==src['key']and digest(key)==src['key_sha256'];allowed=[a for a in range(k)if(a+s)%p<k];assert allowed==src['allowed_macro_heads']
 for panel,raw in enumerate(full):
  phase=panel%2;assert src['phases'][panel]==phase;length=len(raw)-phase;letters=[rng.choice(allowed)for _ in range(length//2)];heads=[h for a in letters for h in[a,(a+s)%p]]
  if length%2:heads.append(rng.randrange(k))
  assert letters==src['letters'][panel]and heads==src['inputs'][panel];positions={c:i for i,c in enumerate(key)};emitted=[];blockstart=None
  for index,h in enumerate(heads):
   if index%2==0:blockstart=positions.copy()
   emitted.append(next(c for c,x in positions.items()if x==h));partner=(h+d)%p;positions={c:((partner if x==h else h if x==partner else x)+s)%p for c,x in positions.items()}
   if index%2:assert all(positions[c]==(blockstart[c]+2*s)%p for c in positions)
  if phase:emitted.insert(0,(emitted[0]+1)%p)
  assert emitted==src['rows'][panel]and len(emitted)==len(raw)
  for _,i,a,b in pairs(emitted,panel,phase):assert b==key[(key.index(a)+d)%p]
 assert src['neighbour']=={str(c):key[(key.index(c)+d)%p]for c in range(p)}
def main():
 start=time.monotonic();rec=json.loads((HERE/'result.json').read_text());sources=json.loads((HERE/'sources.json').read_text());neg=json.loads((HERE/'negative.json').read_text());corpus=json.loads((ROOT/'data/corpus.json').read_text());full=[corpus['full'][n]for n in corpus['names']];assert sum(map(len,full))==1036
 count=0
 for p in [3,4,5]:
  cycles=[]
  for perm in itertools.permutations(range(p)):
   node=0;visited=set()
   while node not in visited:visited.add(node);node=perm[node]
   if node==0 and len(visited)==p:cycles.append(perm)
  for values in itertools.product(range(-1,p),repeat=p):
   items=[('tiny',2*a,a,b)for a,b in enumerate(values)if b>=0];expected=any(all(cycle[a]==b for _,_,a,b in items)for cycle in cycles);assert possible(items,p)==expected;count+=1
 assert count==json.loads((HERE/'preflight.json').read_text())['cases']==8465;certs=0
 for src,report in zip(sources,rec['controls'],strict=True):
  replay_source(src,full);certs+=screen(report,src['rows']);assert next(r for r in report['global_cases']if r['phases']==src['phases'])['check']['possible']
 src=sources[0];mutation=neg['mutation'];panel=mutation['panel'];i,j=mutation['indices'];expected=[r.copy()for r in src['rows']];expected[panel][i],expected[panel][j]=expected[panel][j],expected[panel][i];assert expected==neg['rows'];assert [src['rows'][panel][i],src['rows'][panel][j]]==mutation['before'];assert [neg['rows'][panel][i],neg['rows'][panel][j]]==mutation['after']
 for before,after in zip(src['rows'],neg['rows'],strict=True):assert collections.Counter(before)==collections.Counter(after)and len(before)==len(after)and all(a!=b for a,b in zip(after,after[1:]))
 eligible=[]
 for n,(row,phase)in enumerate(zip(src['rows'],src['phases'])):
  es=pairs(row,n,phase);frequencies=collections.Counter(a for _,_,a,b in es)
  for left,right in itertools.combinations(es,2):
   if left[2]==right[2]or min(frequencies[left[2]],frequencies[right[2]])<2:continue
   copy=row.copy();a,b=left[1]+1,right[1]+1;copy[a],copy[b]=copy[b],copy[a]
   if all(x!=y for x,y in zip(copy,copy[1:])):eligible.append((n,a,b))
 assert eligible[0]==(panel,i,j);certs+=screen(rec['negative'],neg['rows']);certs+=screen(rec['actual'],full)
 assert rec['actual']['local_survivors']==rec['actual']['global_survivors']==0;assert all(x['check']['kind']=='outgoing'for x in rec['actual']['local'])
 for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
 audit=dict(status='PASS',partial_function_oracles=count,physical_sources=2,macro_alphabet_sizes=[len(s['allowed_macro_heads'])for s in sources],full_cells_per_dataset=1036,datasets=4,local_tests=72,global_tests=2048,certificates_checked=certs,actual_local_phase_failures=18,actual_global_failures=512,all_actual_local_certificates='same first output, different second outputs',seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'run.py',HERE/'check.py',HERE/'result.json',HERE/'sources.json',HERE/'negative.json',ROOT/'data/corpus.json']})
 (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
