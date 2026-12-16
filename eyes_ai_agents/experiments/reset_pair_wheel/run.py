"""Static second-from-first neighbour map screen for cancelling macro pairs."""
import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def edges(row,panel,phase):return [dict(panel=panel,start=i,a=row[i],b=row[i+1])for i in range(phase,len(row)-1,2)]
def check(items,p=83):
 forward={};first={}
 for edge in items:
  a,b=edge['a'],edge['b']
  if a in forward and forward[a]!=b:return dict(possible=False,kind='outgoing',certificate=[first[a],edge])
  forward[a]=b;first.setdefault(a,edge)
 backward={};second={}
 for edge in items:
  a,b=edge['a'],edge['b']
  if b in backward and backward[b]!=a:return dict(possible=False,kind='incoming',certificate=[second[b],edge])
  backward[b]=a;second.setdefault(b,edge)
 for start in sorted(forward):
  sequence=[];current=start
  while current in forward and current not in sequence:sequence.append(current);current=forward[current]
  if current in sequence:
   cycle=sequence[sequence.index(current):]
   if len(cycle)<p:return dict(possible=False,kind='short_cycle',certificate=[first[a]for a in cycle])
 return dict(possible=True,kind='extendible',edges=len(forward))
def preflight():
 cases=accepted=0
 for p in [3,4,5]:
  cycles=[]
  for tail in itertools.permutations(range(1,p)):
   order=(0,)+tail;cycles.append({a:b for a,b in zip(order,order[1:]+order[:1])})
  for values in itertools.product(range(-1,p),repeat=p):
   partial={a:b for a,b in enumerate(values)if b>=0};items=[dict(panel='tiny',start=2*a,a=a,b=b)for a,b in partial.items()]
   expected=any(all(cycle[a]==b for a,b in partial.items())for cycle in cycles);actual=check(items,p)['possible'];assert actual==expected;cases+=1;accepted+=actual
  bad=[dict(panel='tiny',start=0,a=0,b=1),dict(panel='tiny',start=2,a=0,b=2)];assert check(bad,p)['kind']=='outgoing'
 assert cases==8465;return dict(cases=cases,extendible=accepted)
def source(full,seed,param):
 rng=random.Random(seed);p,d,s,k=param;key=rng.sample(range(p),p);allowed=[a for a in range(k)if(a+s)%p<k];phases=[];rows=[];inputs=[];letters=[]
 for index,raw in enumerate(full):
  phase=index%2;length=len(raw)-phase;word=[];macro=[]
  for _ in range(length//2):a=rng.choice(allowed);macro.append(a);word.extend([a,(a+s)%p])
  if length%2:word.append(rng.randrange(k))
  deck=key.copy();out=[]
  for h in word:
   out.append(deck[h]);j=(h+d)%p;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
  row=([(out[0]+1)%p]if phase else[])+out;assert len(row)==len(raw)and all(a!=b for a,b in zip(row,row[1:]));rows.append(row);inputs.append(word);letters.append(macro);phases.append(phase)
 mapping={c:key[(key.index(c)+d)%p]for c in range(p)}
 for n,row,phase in zip(range(9),rows,phases):assert all(mapping[e['a']]==e['b']for e in edges(row,n,phase))
 return dict(seed=seed,param=param,key=key,key_sha256=digest(key),allowed_macro_heads=allowed,phases=phases,rows=rows,inputs=inputs,letters=letters,neighbour=mapping)
def negative(src):
 rows=src['rows']
 for panel,(row,phase)in enumerate(zip(rows,src['phases'])):
  es=edges(row,panel,phase);frequencies=collections.Counter(e['a']for e in es)
  for left,right in itertools.combinations(es,2):
   if left['a']==right['a']or min(frequencies[left['a']],frequencies[right['a']])<2:continue
   changed=[r.copy()for r in rows];i,j=left['start']+1,right['start']+1;changed[panel][i],changed[panel][j]=changed[panel][j],changed[panel][i]
   if any(a==b for a,b in zip(changed[panel],changed[panel][1:])):continue
   assert collections.Counter(changed[panel])==collections.Counter(row)
   assert not check(edges(changed[panel],panel,phase))['possible']
   return dict(rows=changed,source_seed=src['seed'],phases=src['phases'],mutation=dict(panel=panel,indices=[i,j],before=[row[i],row[j]],after=[changed[panel][i],changed[panel][j]]))
 raise AssertionError('frozen negative selection has no eligible swap; no resampling')
def screen(rows):
 local=[]
 for panel,row in enumerate(rows):
  for phase in [0,1]:
   es=edges(row,panel,phase);paired={i for e in es for i in[e['start'],e['start']+1]};unpaired=[i for i in range(len(row))if i not in paired]
   local.append(dict(panel=panel,phase=phase,pairs=len(es),unpaired=unpaired,check=check(es)))
 global_cases=[]
 for phases in itertools.product([0,1],repeat=9):global_cases.append(dict(phases=phases,check=check([edge for panel,(row,phase)in enumerate(zip(rows,phases))for edge in edges(row,panel,phase)])))
 return dict(local=local,global_cases=global_cases,local_survivors=sum(r['check']['possible']for r in local),global_survivors=sum(r['check']['possible']for r in global_cases))
def main():
 begin=time.monotonic();small=preflight();save('preflight.json',small);corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];full=[corpus['full'][n]for n in names];assert sum(map(len,full))==1036
 sources=[source(full,829000,(83,33,8,41)),source(full,829001,(83,37,4,41))];save('sources.json',sources);neg=negative(sources[0]);save('negative.json',neg)
 controls=[]
 for src in sources:
  report=screen(src['rows']);true=next(r for r in report['global_cases']if r['phases']==tuple(src['phases']));assert true['check']['possible'];controls.append(report)
 bad=screen(neg['rows']);actual=screen(full);paths=[HERE/n for n in ['PLAN.md','run.py','preflight.json','sources.json','negative.json']]+[ROOT/'data/corpus.json']
 save('result.json',dict(names=names,controls=controls,negative=bad,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}));print('DONE',round(time.monotonic()-begin,3),'s','control global',[r['global_survivors']for r in controls],'negative',bad['global_survivors'],'actual local/global',actual['local_survivors'],actual['global_survivors'],flush=True)
if __name__=='__main__':main()
