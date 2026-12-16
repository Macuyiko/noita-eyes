from gap_root import *
def local(key,guard):
 order={};cls={};allowed={}
 for k in ('E2','W1'):
  seq=[colors[x] for x in key['heads'][k]]
  for i,o in enumerate(forward(seq),bounds[k][0]):order[k,i]=o;cls[k,i]=seq[i-bounds[k][0]]
 back={x:inverse(o) for x,o in order.items()}
 counts=[]
 for q,tree in trees:
  if q[0] not in order or len(q)==1:continue
  good=[]
  for h in range(83):
   H={q[0]:h}
   for a,b,rep in tree:H[b]=back[b][order[a][H[a]]] if rep else H[a]
   if any(H[a]!=H[b] for a in q for b in adj[a] if label(a)!=label(b)):continue
   slots={label(x):order[x][H[x]] for x in q}
   if any(slots[label(x)]!=order[x][H[x]] for x in q):continue
   if len(set((k,u) for (k,c),u in slots.items()))!=len(slots):continue
   if guard:
    if len(set((H[x],cls[x]) for x in q))!=len(set(H.values())):continue
    if any(rows[cls[x]][H[x]] in H.values() for x in q):continue
   good.append(slots)
   if h==key["heads"][q[0][0]][q[0][1]-bounds[q[0][0]][0]]:assert all(H[x]==key["heads"][x[0]][x[1]-bounds[x[0]][0]] for x in q)
  assert good
  counts.append(len(good))
  for kc in good[0]:allowed[kc]={g[kc] for g in good}
 return counts,allowed
def run(key,guard):
 counts,allowed=local(key,guard)
 def tab(k):
  idx={c:v for (a,c),v in allowed.items() if a==k}
  return [{c:{o[x] for x in v} for c,v in idx.items()} for word in product(range(2),repeat=bounds[k][0]-25) for o in [forward(list(word)+[0])[-1]]]
 A,B=tab('E2'),tab('W1')
 shared=sorted(A[0].keys()&B[0].keys())
 stats=Counter()
 out=Counter()
 for i,a in enumerate(A):
  for j,b in enumerate(B):
   if guard and all(a[x]&b[x] for x in shared):out[joint(key,(i,j))]+=1
   stats[tuple(x for x in shared if a[x].isdisjoint(b[x]))]+=1
 return dict(joint=out,options=counts,shared=shared,histogram={str(x):n for x,n in stats.items()})
def joint(key,idx,data=D):
 # One variable per label: position at raw 25.
 O={};T={};G=defaultdict(list)
 for k,code in zip(('E2','W1'),idx):
  pre=list(map(int,format(code,'0%db'%(bounds[k][0]-25))))
  seq=pre+[colors[x] for x in key['heads'][k]]
  for i,o in enumerate(forward(seq),25):
   O[k,i]=o;T[k,i]=seq[i-25];G[data[k][i]].append((k,i))
 I={x:inverse(o) for x,o in O.items()}
 E=defaultdict(list)
 def lab(x):return data[x[0]][x[1]]
 for a,b in edges:
  if a in O and b in O:E[lab(a)].append((a,b));E[lab(b)].append((b,a))
 seen=set();forced={};chosen={}
 for c in sorted(G):
  if c in seen:continue
  q=[c];seen.add(c);links=[]
  for t in q:
   for a,b in E[t]:
    if lab(b) not in seen:
     seen.add(lab(b));q.append(lab(b));links.append((a,b))
  if len(q)==1 and len(G[c])==1:continue
  choices=[]
  for s in range(83):
   pos={c:s}
   for a,b in links:pos[lab(b)]=O[b][I[a][pos[lab(a)]]]
   if len(set(pos.values()))!=len(pos):continue
   if any(I[a][pos[t]]!=I[b][pos[lab(b)]] for t in q for a,b in E[t]):continue
   H=[(I[x][pos[t]],T[x]) for t in q for x in G[t]]
   if len(set(H))!=len(dict(H)):continue
   cc=dict(H)
   if any(rows[u][h] in cc for h,u in cc.items()):continue
   choices.append((pos,cc))
  if not choices:return 'component'
  if len(choices)==1:
   pos,cc=choices[0]
   if set(pos.values())&set(forced.values()):return 'collision'
   if any(chosen.get(h,u)!=u for h,u in cc.items()):return 'class'
   chosen.update(cc);forced.update(pos)
   if any(rows[u][h] in chosen for h,u in chosen.items()):return 'guard'
 return 'open'
def check(key):
 rng=random.Random(2154)
 for trial in range(32):
  deck=rng.sample(range(83),83);data={};idx=[]
  for k in ('E2','W1'):
   pre=[rng.randrange(37) for i in range(bounds[k][0]-25)]
   idx.append(int(''.join(str(colors[x]) for x in pre),2))
   data[k]=[None]*25;d=deck[:]
   for x in pre+key['heads'][k]:
    data[k].append(d[x]);nxt=[None]*83
    for i,j in enumerate(rows[colors[x]]):nxt[j]=d[i]
    d=nxt
  assert joint(key,idx,data)=='open'
 return 32
if __name__=='__main__':
 tests=[]
 for item in json.loads(raw)['keys']:
  key=item['key'];assert replay(key)==item['audit']
  for guard in (False,True):
   r=run(key,guard);r["key_sha"]=item["audit"]["key_sha"]
   if guard:r["controls"]=check(key)
   tests.append(r)
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(corpus=sha(C.read_bytes()),dependency=sha(raw),script=sha(q.read_bytes()),tests=tests,coordinates='raw zero based E2[25,98) W1[25,90)'),indent=2))
