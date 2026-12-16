from clip_insert import *
starts=[('E2',45),('E2',80),('W1',40),('W1',70)]
def ratio(a,b):return a*pow(b,-1,83)%83
def scaled(xs):
 return {frozenset(x*s%83 for x in xs) for s in range(1,83)}
def feasible(vectors,sz):
 # Normalize first set by its first member. Enumerate permitted alphabets directly.
 first=frozenset(ratio(x,vectors[0][0]) for x in vectors[0])
 if len(first)>sz:return False
 options=[scaled(g) for g in vectors[1:]]
 def rec(pool,j):
  if j==len(options):return True
  return any(len(pool|v)<=sz and rec(pool|v,j+1) for v in options[j])
 return rec(first,0)
def scan_sp(sp,masked):
 r={x:u for x,u in enumerate(sp[7:]) if u>=0}
 graph=defaultdict(list)
 for g,s,c in zip(west(D,[]),sp[:4:2],sp[1:4:2]):
  for x,y in g:
   graph[x].append((y,s,c));graph[y].append((x,ratio(1,s),ratio(-c,s)))
 def extend(q,x,v):
  z=q.copy();todo=[(x,v%83)]
  while todo:
   a,b=todo.pop()
   if a in z:
    if z[a]!=b:return
    continue
   if b in z.values():return
   z[a]=b
   todo.extend((k,(b*m+h)%83) for k,m,h in graph[a])
  return z
 seq=[[D[name][pos+j] for j in (0,1,2,4,11)] for name,pos in starts]
 result=Counter()
 # Build the first triple as four affine copies, choosing missing endpoints.
 for u in range(83):
  q=extend(r,seq[0][1],u)
  if not q:continue
  a,b,c,d,e=seq[0]
  frac=ratio(q[b]-q[a],q[c]-q[a])
  for x,y,z,_,_ in seq[1:2]+seq[3:]:
   if y not in q:q=extend(q,y,q[x]+frac*(q[z]-q[x]))
   else:q=extend(q,x,ratio(q[y]-frac*q[z],1-frac))
   if not q:break
  if not q:continue
  result['initial']+=1
  for v in range(83):
   l,m,n,_,_=seq[2]
   f=extend(q,l,v)
   if not f:continue
   f=extend(f,n,v+ratio(f[m]-v,frac))
   if not f:continue
   for w in range(83):
    h=extend(f,d,w)
    if not h:continue
    def length(i,j):
     return [ratio(h[g[j]]-h[g[i]],h[g[2]]-h[g[0]]) for g in seq]
    vectors=[length(2,3),[ratio(y,x) for x,y in zip(length(2,3),length(0,3))]]
    result['four']+=1
    if not feasible(vectors,3):continue
    result['two_gaps']+=1
    assert not feasible(vectors,2)
    if not feasible(vectors+[[ratio(h[g[4]]-h[g[1]],h[g[3]]-h[g[0]]) for g in seq[2:]]],3):continue
    for k in range(83):
     f0=extend(h,seq[0][4],k)
     if not f0:continue
     for z in range(83):
      p=extend(f0,seq[1][4],z)
      if not p:continue
      vec3=[ratio(p[g[4]]-p[g[1]],p[g[3]]-p[g[0]]) for g in seq]
      if feasible(vectors+[vec3],3):masked.append((sp,p))
 return result
def pack_rest(sp,r):
 gs=west(D,[])
 comps=[g for g in components(sum(gs,[])) if g[0] not in r]
 def visit(j,z):
  if j==len(comps):return z
  c=comps[j]
  for start in range(83):
   if start in z.values():continue
   p=z.copy();p[c[0]]=start
   for _ in c:
    for g,s,t in zip(gs,sp[:4:2],sp[1:4:2]):
     for x,y in g:
      if x in p:p[y]=(p[x]*s+t)%83
      if y in p:p[x]=ratio(p[y]-t,s)
   if len(set(p.values()))!=len(p) or any(p[k]!=v for k,v in z.items()):continue
   result=visit(j+1,p)
   if result:return result
 z=visit(0,r)
 assert z and all((z[x]*s+t)%83==z[y] for g,s,t in zip(gs,sp[:4:2],sp[1:4:2]) for x,y in g)
 return z

def physical_controls():
 rng=random.Random(2150);records=[]
 for size in (2,3):
  for _ in range(100):
   while True:
    factors=rng.sample(range(1,83),size)
    rows=[(rng.choice(factors),rng.randrange(83)) for _ in range(83)]
    word=rng.choices(range(83),k=12)
    out=[];words=[];states=[]
    for i in range(4):
     h=word.copy()
     for pos in (3,6,9):h[pos]=rng.randrange(83)
     a,b=rng.randrange(1,83),rng.randrange(83)
     states.append([a,b]);words.append(h)
     seq=[]
     for x in h:
      seq.append((a*x+b)%83)
      m,t=rows[x];a,b=a*m%83,(b+a*t)%83
     out.append(seq)
    lens=[[(s[j]-s[i])%83 for s in out] for i,j in [(0,2),(5,4),(7,8),(10,11)]]
    if all(all(v) for v in lens):break
   vectors=[[ratio(y,x) for x,y in zip(l,r)] for l,r in zip(lens,lens[1:])]
   assert feasible(vectors,size)
   records.append(sha(json.dumps([rows,words,states]).encode()))
 return records
if __name__=="__main__":
 from clip_gap import check3,ext
 edges=policies(D)[1]
 tied=components(edges)
 for k in (0,1,2,4,5,7,8,10,11):
  assert any(set((name,t+k) for name,t in starts)<=set(group) for group in tied)
 assert any({("E2",57),("E2",92)}<=set(group) for group in tied)
 for name,t in starts:
  v=D[name][t:t+12]
  assert v[0]==v[7] and v[1]==v[10] and v[2]==v[5] and v[4]==v[8]
 masked=[]
 totals=sum((scan_sp(s,masked) for s in specs()),Counter())
 assert len(masked)==1
 sp,q=masked[0];r=pack_rest(sp,q)
 dest=(q[D["E2"][90]]+ratio((q[D["E2"][91]]-q[D["E2"][90]])*(q[D["E2"][57]]-q[D["E2"][55]]),q[D["E2"][56]]-q[D["E2"][55]]))%83
 forecast=next(x for x in q if q[x]==dest)
 assert forecast==31 and D["E2"][92]==5
 paths=[(s,z,d) for s in specs() for z,d in check3(s)]
 assert len(paths)==totals["two_gaps"] and not any(list(ext(s,z,d)) for s,z,d in paths)
 controls=physical_controls()
 p=Path(__file__)
 files=[p,source]+[p.with_name("clip_"+k+".py") for k in ("binary","three","gap","insert","stutter","transfer")]
 report=dict(corpus=sha(C.read_bytes()),hashes={v.name:sha(v.read_bytes()) for v in files},coordinates="Raw zero based E2 45,80 W1 40,70. West E5[33:99) against W4[34:67)+[68:101).",checks=controls,counts=totals,masked_placements=len(masked),west=sp[:4],partial=q,pack=r,predicted=forecast,actual=D['E2'][92])
 p.with_suffix('.json').write_text(json.dumps(report,indent=2))
 print(totals,sp[:4],len(q),len(r),forecast)
