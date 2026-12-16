from gap_bridge import *
from math import prod
from collections import Counter
import hashlib
raw=p.with_suffix('.json').read_bytes()
def domains(data,k,word,classes):
 order=forward(word)
 allslots=(1<<83)-1;result={}
 for i,(c,t) in enumerate(zip(data[k][25:],word)):
  mask=sum(1<<order[i][j] for j,u in enumerate(colors) if u==t or not classes)
  result[c]=result.get(c,allslots)&mask
 return result
def matching(d):
 match={}
 def put(x,seen):
  bits=d[x]
  while bits:
   y=bits&-bits;bits-=y
   if y in seen:continue
   seen.add(y)
   if y not in match or put(match[y],seen):
    match[y]=x;return True
  return False
 return all(put(x,set()) for x in sorted(d,key=lambda i:d[i].bit_count()))
def scan(data,key,classes,plant=None):
 tables=[]
 for k in ('E2','W1'):
  suffix=[colors[x] for x in key['heads'][k]]
  tab=[]
  for prefix in product(range(2),repeat=bounds[k][0]-25):
   d=domains(data,k,list(prefix)+suffix,classes)
   if plant and list(prefix)==plant[k]:
    assert all(mask>>plant['deck'].index(c)&1 for c,mask in d.items())
   tab.append(d)
  tables.append(tab)
 A,B=tables;shared=sorted(A[0].keys()&B[0].keys())
 stats=Counter();first=None
 for i,a in enumerate(A):
  for j,b in enumerate(B):
   bad=[x for x in shared if not a[x]&b[x]]
   stats[len(bad)]+=1
   if bad:continue
   d=a|b
   for x in shared:d[x]=a[x]&b[x]
   if matching(d):
    first=[i,j];break
  if first:break
 return dict(shared=shared,empty_hist=dict(sorted(stats.items())),first=first)
def control(key):
 rng=random.Random(2153)
 deck=rng.sample(range(83),83)
 data={};plant={'deck':deck}
 for k in ('E2','W1'):
  h=[rng.randrange(37) for i in range(bounds[k][0]-25)]
  plant[k]=[colors[x] for x in h]
  data[k]=[None]*25;d=deck[:]
  for x in h+key['heads'][k]:
   data[k].append(d[x]);nxt=[None]*83
   for i,j in enumerate(rows[colors[x]]):nxt[j]=d[i]
   d=nxt
 result=scan(data,key,True,plant)
 assert result['first']
 return dict(result=result,key_sha=sha(json.dumps(plant,sort_keys=True).encode()))
if __name__=='__main__':
 tests=[]
 for record in json.loads(raw)['keys']:
  key=record['key'];assert replay(key)==record['audit']
  test=dict(key_sha=record['audit']['key_sha'],control=control(key),fixed=scan(D,key,True),relaxed=scan(D,key,False))
  tests.append(test)
  for t in ('fixed','relaxed'):
   print(t,len(test[t]['shared']),test[t]['empty_hist'],test[t]['first'])
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(tests=tests,corpus=sha(C.read_bytes()),dependency=sha(raw),script=sha(q.read_bytes()),coordinates='raw zero based E2[25,98) W1[25,90)'),indent=2))
