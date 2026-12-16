"""Independent literal tiny trees and vectorized full-size relation audit."""
import ctypes as C,functools,itertools,json,random,time,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def prefixes(rows):
 ids={():0};families=[{}];paths=[]
 for row in rows:
  prefix=();path=[]
  for c in row:
   old=ids[prefix];prefix+=(c,)
   if prefix not in ids:ids[prefix]=len(families);families.append({})
   families[old][c]=ids[prefix];path.append(ids[prefix])
  paths.append(path)
 return families,paths
def matching(options):
 owner={}
 def augment(i,seen):
  for x in options[i]:
   if x in seen:continue
   seen.add(x)
   if x not in owner or augment(owner[x],seen):owner[x]=i;return True
  return False
 return all(augment(i,set())for i in sorted(range(len(options)),key=lambda i:len(options[i])))
def tiny_oracle(rows,param):
 families,_=prefixes(rows);p,d,s,k=param
 @functools.lru_cache(None)
 def okay(node,a,b):
  deck=[None]*p;deck[a]=0;deck[b]=1;free=iter(range(2,p))
  for i in range(p):
   if deck[i]is None:deck[i]=next(free)
  options=[]
  for c,child in families[node].items():
   heads=[i for i in range(k)if(deck[i]==c if c in [0,1]else deck[i]not in [0,1])];allowed=[]
   for h in heads:
    updated=deck.copy();j=(h+d)%p;updated[h],updated[j]=updated[j],updated[h];updated=updated[-s:]+updated[:-s]if s else updated
    if okay(child,updated.index(0),updated.index(1)):allowed.append(h)
   options.append(allowed)
  return matching(options)
 return {a*p+b for a in range(p)for b in range(p)if a!=b and okay(0,a,b)}
def vector_single(rows,param,A):
 families,_=prefixes(rows);p,d,s,k=param;assert k-2>=max(map(len,families));a=np.arange(p);normal=(a+s)%p;h=(a-d)%p;touch=(h+s)%p;eligible=(h<k)&(h!=a);emit=(a+d+s)%p;table=np.ones((len(families),p),bool)
 for node in range(len(families)-1,-1,-1):
  okay=np.ones(p,bool);forced=np.zeros(p,np.uint8)
  for label,child in families[node].items():
   allowed=table[child]
   if label==A:okay&=(a<k)&allowed[emit]
   else:
    r=allowed[normal];t=eligible&allowed[touch];okay&=r|t;forced+=~r
  table[node]=okay&(forced<=1)
 return sum(int(x)<<i for i,x in enumerate(table[0]))
def vector_pair(rows,param,A,B):
 families,_=prefixes(rows);p,d,s,k=param;assert k-4>=max(map(len,families));a=np.repeat(np.arange(p),p);b=np.tile(np.arange(p),p);size=p*p
 def moved(h):
  partner=(h+d)%p;pa=(np.where(a==h,partner,np.where(a==partner,h,a))+s)%p;pb=(np.where(b==h,partner,np.where(b==partner,h,b))+s)%p
  return pa*p+pb
 ea,eb=moved(a),moved(b);ha=(a-d)%p;hb=(b-d)%p;ta,tb=moved(ha),moved(hb);va=(ha<k)&(ha!=a)&(ha!=b);vb=(hb<k)&(hb!=a)&(hb!=b);normal=((a+s)%p)*p+(b+s)%p
 table=np.empty((len(families),size),bool)
 for node in range(len(families)-1,-1,-1):
  okay=a!=b;forced=np.zeros(size,np.uint8);onlya=forced.copy();onlyb=forced.copy()
  for label,child in families[node].items():
   allowed=table[child]
   if label==A:okay&=(a<k)&allowed[ea]
   elif label==B:okay&=(b<k)&allowed[eb]
   else:
    r=allowed[normal];x=va&allowed[ta];y=vb&allowed[tb];okay&=r|x|y;forced+=~r;onlya+=(~r)&x&(~y);onlyb+=(~r)&y&(~x)
  table[node]=okay&(forced<=2)&(onlya<=1)&(onlyb<=1)
 return table[0].reshape(p,p)
def replay_source(src):
 assert digest(src['key'])==src['key_sha256'];key=src['key']
 for inputs,row in zip(src['inputs'],src['rows'],strict=True):
  positions={c:i for i,c in enumerate(key)};out=[]
  for h in inputs:
   out.append(next(c for c,x in positions.items()if x==h));partner=(h+33)%83;positions={c:((partner if x==h else h if x==partner else x)+8)%83 for c,x in positions.items()}
  assert out==row
def main():
 begin=time.monotonic();result=json.loads((HERE/'result.json').read_text());pre=json.loads((HERE/'preflight.json').read_text());sources=json.loads((HERE/'sources.json').read_text());filters=json.loads((HERE/'filter.json').read_text());physical=valid=0
 library=C.CDLL(str(HERE/'project.dll'));library.capacity.argtypes=[C.c_int,C.POINTER(C.c_int),C.c_int];capacity_cases=0
 for cap in range(4):
  for n in range(4):
   for masks in itertools.product(range(8),repeat=n):
    options=[([i for i in range(cap)]if mask&1 else[])+([cap]if mask&2 else[])+([cap+1]if mask&4 else[])for mask in masks]
    assert bool(library.capacity(cap,(C.c_int*n)(*masks),n))==matching(options);capacity_cases+=1
 for index,case in enumerate(pre['cases']):
  expected=tiny_oracle(case['rows'],case['param']);assert expected==set(case['relation']);p,d,s,k=case['param']
  if index<50 or 100<=index<110:
   for key in itertools.permutations(range(p)):
    physical+=1;okay=True
    for row in case['rows']:
     pos={c:i for i,c in enumerate(key)}
     for c in row:
      h=pos[c]
      if h>=k:okay=False;break
      partner=(h+d)%p;pos={c:((partner if x==h else h if x==partner else x)+s)%p for c,x in pos.items()}
     if not okay:break
    if okay:assert key.index(0)*p+key.index(1)in expected;valid+=1
 assert physical==pre['physical_keys']==56400 and valid==pre['valid_physical_keys']
 full=json.loads((ROOT/'data/corpus.json').read_text());raw=[full['full'][n]for n in full['names']];assert sum(map(len,raw))==1036
 for src in sources:replay_source(src)
 assert prefixes(sources[0]['rows'])[1]==prefixes([r[1:]for r in raw])[1]
 rng=random.Random(827000);key=rng.sample(range(83),83);assert sources[1]['key']==key;families,paths=prefixes(raw);edgeheads={}
 for family in families:
  for node,h in zip(family.values(),rng.sample(range(41),len(family))):edgeheads[node]=h
 assert [[edgeheads[v]for v in path]for path in paths]==sources[1]['inputs'];assert prefixes(sources[1]['rows'])[1]==paths
 pairs=list(itertools.combinations(range(83),2));rng=random.Random(827999);sample={0,len(pairs)-1}
 while len(sample)<8:sample.add(rng.randrange(len(pairs)))
 records=[];total_relations=0
 for rec,filterrec in zip(result['controls']+list(result['actual'].values()),filters,strict=True):
  assert rec['complete']and len(rec['counts'])==3403 and rec['param']==[83,33,8,41];rows=rec['rows'];name=rec['name'];assert rec['rows_sha256']==digest(rows)
  packed=(HERE/(name+'.bin')).read_bytes();assert sha(HERE/(name+'.bin'))==rec['relations_sha256'];bits=np.unpackbits(np.frombuffer(packed,np.uint8),bitorder='little').reshape(3403,rec['stride']*8);assert not bits[:,6889:].any();matrices=bits[:,:6889].reshape(3403,83,83).astype(bool);assert matrices.sum(axis=(1,2)).tolist()==rec['counts']
  singles=[vector_single(rows,rec['param'],c)for c in range(83)];assert singles==rec['single'];extra=[]
  for i,(A,B)in enumerate(pairs):
   baseline=np.array([bool(singles[A]>>a&1)for a in range(83)])[:,None]&np.array([bool(singles[B]>>b&1)for b in range(83)])[None,:];np.fill_diagonal(baseline,False);assert not(matrices[i]&~baseline).any();extra.append(int(baseline.sum()-matrices[i].sum()))
  assert extra==rec['extra_forbidden'];chosen=sample|set(filterrec['used_pairs'])
  if rec['empty_pairs']:chosen.add(pairs.index(tuple(rec['empty_pairs'][0])))
  for i in sorted(chosen):assert np.array_equal(vector_pair(rows,rec['param'],*pairs[i]),matrices[i]);total_relations+=1
  if name.startswith('source'):
   source=sources[int(name[-1])];assert all(matrices[i,source['key'].index(A),source['key'].index(B)]for i,(A,B)in enumerate(pairs))
  domains=singles.copy()
  for step in filterrec['trace']:
   if step['kind']=='arc':
    a,b=step['a'],step['b'];assert domains[a]==step['before']and domains[b]==step['other'];i=step['pair'];A,B=pairs[i];matrix=matrices[i]if a==A else matrices[i].T;allowedB=np.array([bool(domains[b]>>v&1)for v in range(83)]);new=sum(1<<v for v in range(83)if domains[a]>>v&1 and(matrix[v]&allowedB).any());assert new==step['after'];domains[a]=new
   else:
    assert step['kind']=='matching'and domains==step['before'];new=step['after']
    for card in range(83):
     assert not new[card]&~domains[card]
     for slot in range(83):
      if domains[card]>>slot&1 and not new[card]>>slot&1:
       options=[[j for j in range(83)if mask>>j&1]for mask in domains];options[card]=[slot];assert not matching(options)
    domains=new
  assert domains==filterrec['domains']and filterrec['consistent'];assert matching([[v for v in range(83)if mask>>v&1]for mask in domains])
  if name.startswith('actual'):assert rows==[r[int(name[-1]):]for r in raw]
  records.append(dict(name=name,single_domain_mass=sum(x.bit_count()for x in singles),root_domain_mass=sum(x.bit_count()for x in domains),recomputed_pairs=sorted(chosen),extra_pairs=sum(x>0 for x in extra),extra_forbidden=sum(extra),min_pair_support=min(rec['counts'])))
 for p,h in result['hashes'].items():assert sha(ROOT/p)==h
 audit=dict(status='PASS',capacity_cases=capacity_cases,tiny_trees=200,physical_keys=physical,valid_physical_keys=valid,full_pair_relations_recomputed=total_relations,single_domains_recomputed=332,records=records,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'project.c',HERE/'project.dll',HERE/'run.py',HERE/'filter.py',HERE/'check.py',HERE/'result.json',HERE/'filter.json',HERE/'sources.json',ROOT/'data/corpus.json']})
 (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
