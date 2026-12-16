from clip_slope import *
def pack(i,j,basis,trips,budget=100000):
 gs=west(D,[])
 comps=components(sum(gs,[]))
 giant=max(comps,key=len)
 r={x:x for x in range(83)}
 for p in sorted(basis,reverse=True):
  r[p]=-sum(r[x]*k for x,k in basis[p].items())%83
 assert len({r[x] for x in giant})==len(giant)
 z=pow((r[6]-r[5])%83,-1,83)
 r={x:(r[x]-r[5])*z%83 for x in giant}
 # Normalize each affine chart with any giant-component pair.
 aff=[]
 for g,s in zip(gs,(i,j)):
  x,y=next((x,y) for x,y in g if x in r)
  aff.append((s,(r[y]-s*r[x])%83))
 adj={}
 for g,(s,v) in zip(gs,aff):
  inv=pow(s,-1,83)
  for x,y in g:
   adj.setdefault(x,[]).append((y,s,v))
   adj.setdefault(y,[]).append((x,inv,-inv*v))
 extras=set(sum(([x,y] for g in trips for x,y in g),[]))-set(adj)
 todo=[g for g in comps if g!=giant]+[[x] for x in sorted(extras)]
 choices=[]
 for g in todo:
  opts=[]
  for k in range(83):
   q=[g[0]];row={q[0]:k}
   for x in q:
    for y,s,v in adj.get(x,[]):
     if y not in row:row[y]=(s*row[x]+v)%83;q.append(y)
   if len(set(row.values()))==len(row) and set(row.values()).isdisjoint(r.values()):
    opts.append((sum(1<<int(u) for u in row.values()),row))
  choices.append(opts)
 def test():
  for g in trips:
   (a,b),(c,d),(e,f)=g
   if a in r and b in r and c in r and d in r and e in r and f in r:
    if ((r[c]-r[a])*(r[f]-r[b])-(r[e]-r[a])*(r[d]-r[b]))%83:return False
  return True
 def walk(left,used):
  nonlocal budget
  budget-=1
  if budget<0:raise TimeoutError
  if not left:return True
  def priority(k):
   score=0
   for g in trips:
    missing={x for p in g for x in p if x not in r}
    if missing.intersection(todo[k]):score+=1000//len(missing)**2
   return len(choices[k])-score
  k=min(left,key=priority)
  for mask,row in choices[k]:
   if mask&used:continue
   r.update(row)
   if test() and walk(left-{k},used|mask):return True
   for x in row:del r[x]
  return False
 try:yes=test() and walk(set(range(len(todo))),0)
 except TimeoutError:return 'cap'
 if not yes:return None
 assert len(set(r.values()))==len(r)
 for g,(s,v) in zip(gs,aff):assert all((r[y]-r[x]*s-v)%83==0 for x,y in g)
 return r
if __name__=="__main__":
 ts=[g for g in complete(policies(D)[1],()) if len(g)==3]
 for i,j,b in check():
  r=pack(i,j,b,[]);v=pack(i,j,b,ts,2000)
  print(i,j,bool(r),v if not isinstance(v,dict) else 'ok',flush=True)
