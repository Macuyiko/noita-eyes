from gap_bridge import *
p=Path(__file__)
rng=random.Random(2157)
cells=[(i,j) for i in range(4) for j in range(12)]
def label(x):
 i,j=x;k,s=starts[i]
 return D[k][s+j]
adj=defaultdict(list)
for x,y in itertools.combinations(cells,2):
 if label(x)==label(y) or (x[1]==y[1] and x[1] not in gaps):
  adj[x].append(y);adj[y].append(x)
trees=[];seen=set()
for x in [(0,1),(0,2),(0,0),(0,11)]+cells:
 if x in seen:continue
 seen.add(x);q=[x];links=[]
 for a in q:
  for b in adj[a]:
   if b not in seen:
    seen.add(b);q.append(b);links.append((a,b,label(a)==label(b)))
 trees.append((q,links))
def trial():
 n=41;axes=[(0,0),(1,0),(rng.randrange(2,n),1)]
 R=[[((a-j)%n if j<n else n+(b-(j-n))%(83-n)) for j in range(83)] for a,b in axes]
 def bits(k):return [rng.randrange(3) for _ in range(k)]
 base=bits(12);base[4]=2;base[5]=rng.randrange(2)
 base[7]=rng.randrange(2) if base[6]==2 else 2
 us=[0,rng.randrange(2),rng.randrange(2),1]
 words=[]
 for u in us:
  w=base[:];w[3]=u;w[9]=1-u;words.append(w)
 seqs={};O={};I={};T={}
 for k,i in [('E2',0),('W1',2)]:
  a=starts[i][1];b=starts[i+1][1]
  seqs[k]=bits(a-25)+words[i]+bits(b-a-12)+words[i+1]
  o=list(range(83))
  for j,t in enumerate(seqs[k],25):
   if a<=j<a+12 or b<=j<b+12:
    x=(i,j-a) if j<b else (i+1,j-b)
    O[x]=o;I[x]=inverse(o);T[x]=t
   o=[o[h] for h in R[t]]
 deck={};C={};blocked=set()
 for m,(q,links) in enumerate(trees):
  hs=list(range(n) if m==0 else range(n,83) if m in (1,2) else range(83));rng.shuffle(hs)
  for h in hs:
   if h in blocked:continue
   H={q[0]:h}
   for a,b,rep in links:
    j=I[b][O[a][H[a]]] if rep else H[a]
    if j in blocked:break
    H[b]=j
   else:
    V={label(x):O[x][j] for x,j in H.items()}
    if any(O[x][j]!=V[label(x)] for x,j in H.items()):continue
    if len(set(V.values()))!=len(V) or set(deck)&set(V.values()):continue
    if any(H[x]!=H[y] for x in q for y in adj[x] if label(x)!=label(y)):continue
    F=C|{j:T[x] for x,j in H.items()}
    if any(F.get(j)!=t for j,t in C.items()) or any(F[j]!=T[x] for x,j in H.items()):continue
    B={R[t][j] for j,t in F.items()}
    if B&F.keys():continue
    deck.update({j:c for c,j in V.items()});C=F;blocked=B;break
  else:return m
 if set(C.values())!={0,1,2}:return 99
 free=iter(sorted(set(range(83))-set(deck.values())))
 return dict(axes=axes,root25=[deck[j] if j in deck else next(free) for j in range(83)],classes=sorted(C.items()),words=seqs)
if __name__=='__main__':
 stats=Counter()
 for i in range(200000):
  r=trial()
  if isinstance(r,dict):
   print(i,stats,r['axes'],flush=True)
   p.with_suffix('.json').write_text(json.dumps(dict(script=sha(p.read_bytes()),corpus=sha(C.read_bytes()),key=r,key_sha=sha(json.dumps(r,sort_keys=True).encode()),trial=i,stats=stats),indent=2));break
  stats[r]+=1
  if i%10000==9999:print(i,stats,flush=True)
