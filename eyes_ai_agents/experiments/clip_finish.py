from clip_insert_check import *
from collections import defaultdict,Counter
checks=Counter()
def complete(i,sp,hit,cap=5,limit=83,enumerate_all=False,extra=False):
 _,m,b,t,z,rk=hit
 R,T=sp[:2],sp[2:4];C=mul(T,rev(R));F=(m,b)
 p=rk[D['W4'][67]]
 def step(h):return C if (h==t)==(p==t) else F
 def act(k):return C if (k=='1')==(p==t) else F
 # Reconstruct the common entry map from the chosen W4 backward sequence.
 W=(1,0)
 for k in z[:46]:W=mul(W,rev(act(k)))
 seq={'W4':z[:46][::-1]+str(int(p==t))+z[58:],'E5':z[46:58][::-1]+z[:33][::-1]+z[58:]}
 constraints=defaultdict(list)
 for name,q in seq.items():
  g=W
  for j,k in enumerate(q,21):
   constraints[D[name][j]].append((rev(g),k=='1'))
   g=mul(g,act(k))
 if extra:
  x=D['E5'][99];assert x==72 and rk[x]>=0
  h=val(rev(g),rk[x]);assert h==74
  constraints[x].append((rev(g),False))
 graph=defaultdict(list)
 for g,f in zip(west(D,[]),[R,T]):
  for x,y in g:graph[x].append((y,f));graph[y].append((x,rev(f)))
 def evaluate(row):
  u=set();blocked=set()
  for x,v in row.items():
   for f,flag in constraints[x]:
    h=val(f,v)
    if (h==t)!=flag:return None
    u.add(h);blocked.add(val(rev(step(h)),h))
  return u,blocked
 known={x:v for x,v in enumerate(rk) if v>=0}
 pair=evaluate(known)
 if pair is None:return "trigger"
 U,B=pair
 if len(U&B)>cap:return "late"
 seen=set(known);used=set(known.values());options=[]
 for x in list(constraints):
  if x in seen:continue
  rows=[]
  for v in range(83):
   q=[x];row={x:v}
   for h in q:
    for y,f in graph[h]:
     if y not in row:row[y]=val(f,row[h]);q.append(y)
   seen.update(q)
   if used.intersection(row.values()) or len(set(row.values()))!=len(row):continue
   pair=evaluate(row)
   if pair is None:continue
   a,b=pair
   if len((U|a)&(B|b))<=cap:rows.append((set(row.values()),a,b,row))
  if not rows:return 'empty'
  options.append(rows)
 options.sort(key=len)
 def walk(i,u,b,r,assigned):
  if len(u)>limit:return False
  if i==len(options):
   free=iter(sorted(set(range(83))-r))
   rank=[assigned[x] if x in assigned else next(free) for x in range(83)]
   assert len(set(rank))==83
   allheads=set()
   for name,q in seq.items():
    g=W;hs=[];out=[]
    for j,k in enumerate(q,21):
     h=val(rev(g),rank[D[name][j]])
     assert (h==t)==(k=='1')
     hs.append(h);g=mul(g,step(h))
    g=W
    for h in hs:
     out.append(rank.index(val(g,h)))
     g=mul(g,step(h))
    assert out==D[name][21:21+len(q)]
    allheads.update(hs)
    if name=='W4':w=hs
    else:e=hs
   assert e[12:]==w[13:46]+w[47:]
   forbidden=sorted((x,y) for x in allheads for y in allheads if val(step(x),y)==x)
   assert len({y for x,y in forbidden})==cap
   witness=dict(rank=rank,entry=W,trigger=t,trigger_map=step(t),ordinary_map=step((t+1)%83),heads=sorted(allheads),forbidden=forbidden,west=w,east=e)
   if enumerate_all:
    scores=[]
    for name,q in seq.items():
     g=W
     for k in q:g=mul(g,act(k))
     for j in range(21+len(q),len(D[name])):
      if D[name][j] not in assigned:break
      h=val(rev(g),rank[D[name][j]])
      if h not in allheads:break
      g=mul(g,step(h))
     scores.append((j,h,h in allheads,D[name][j] in assigned))
    checks[str(scores)]+=1
    return False
   print("KEY",W,t,step(t),step((t+1)%83),len(allheads),forbidden)
   Path(__file__).with_suffix('.key.json').write_text(json.dumps(witness,indent=2))
   return True
  return any(not r&w and len((u|a)&(b|c))<=cap and walk(i+1,u|a,b|c,r|w,assigned|row) for w,a,c,row in options[i])
 return 'possible' if walk(0,U,B,used,known) else 'packing'
def main():
 spec=list(specs());results=[]
 for i,_,hits in json.loads(p.with_name("clip_soft.json").read_bytes())['results']['5']:
  for m,b in sorted({tuple(x[1:3]) for x in hits}):
   sp=spec[i].copy();sp[4:7]=[m,m,b]
   vals=[5,50000000]+D['W4'][21:101]+D['E5'][21:99]+[i]+sp
   z=subprocess.run([str(Path(os.environ["TEMP"])/'clip_all.exe')],input=' '.join(map(str,vals)),text=True,capture_output=True,check=True)
   lines=z.stdout.splitlines();count=Counter()
   for l in lines[:-1]:
    xs=l.split()[1:]
    hit=[*map(int,xs[:4]),xs[4],list(map(int,xs[5:]))]
    outcome=complete(i,sp,hit)
    if outcome=='possible':
     for size in range(37,0,-1):
      if complete(i,sp,hit,limit=size)!='possible':
       assert complete(i,sp,hit,extra=True)=='late';complete(i,sp,hit,limit=size+1,enumerate_all=True);print('minimum',size+1,checks.most_common(6),sum(checks.values()));outcome=f'minimum {size+1}';break
    count[outcome]+=1
   assert int(lines[-1].split()[4])==0 and sum(count.values())>0
   print(i,m,b,count);results.append([i,m,b,count])
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(corpus=sha(C.read_bytes()),hashes={v.name:sha(v.read_bytes()) for v in [q,q.with_name('clip_all.c'),q.with_name('clip_soft.json'),q.with_suffix('.key.json')]},results=results,extensions=checks,extra_E5=dict(raw=99,eye=72,head=74,cap5='rejected before packing')),indent=2))
if __name__=='__main__':main()
