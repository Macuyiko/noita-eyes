from clip_transfer import *
def abelian(gs):
 # Integer unit pivots only, independent per connected component.
 adj={}
 for i,g in enumerate(gs):
  for x,y in g:
   adj.setdefault(x,[]).append((y,i,1));adj.setdefault(y,[]).append((x,i,-1))
 seen=set();groups=[]
 def reduce(v):
  for p,r in basis.items():
   if v[p]:
    q=v[p]
    v=[a-q*b for a,b in zip(v,r)]
  return v
 for a in adj:
  if a in seen:continue
  basis={}
  q=[a];vals={a:[0]*len(gs)};groups.append((vals,basis))
  for x in q:
   for y,i,s in adj[x]:
    v=vals[x].copy();v[i]=v[i]+s
    if y not in vals:vals[y]=v;q.append(y)
    elif s==1 and vals[y]!=v:
     v=reduce([u-w for u,w in zip(v,vals[y])])
     if 1 in v or -1 in v:
      j=next(j for j,k in enumerate(v) if abs(k)==1)
      z=v[j]
      basis[j]=[k*z for k in v]
  seen.update(q)
 for vals,basis in groups:
  found={}
  for x,v in vals.items():
   k=tuple(reduce(v))
   if k in found:return found[k],x
   found[k]=x
 return None

def adjacent(edges,d):
 return [g for g in chains_no_merge(edges,d) if len(g)>1]
def chains_no_merge(edges,d):
 bylabel=defaultdict(list)
 idx={(u,v):i for i,(u,v,*_) in enumerate(edges)}
 adj=[]
 for i,((x,s),(y,t),*_) in enumerate(edges):
  bylabel[d[x][s],d[y][t]].append(i)
  j=idx.get(((x,s+1),(y,t+1)))
  if j is not None:adj.append((i,j))

 ret=[]
 for g in components(adj+[(i,i) for i in range(len(edges))]):
  ret.append(list(dict.fromkeys((d[edges[i][0][0]][edges[i][0][1]],d[edges[i][1][0]][edges[i][1][1]]) for i in g)))
 return ret
def complete(edges,ts,d=D):
 extra=[(('E5',i+33),('W4',i+34+(i>=33))) for i in range(66) if i not in ts]
 closure=[p for g in components(edges+extra) for p in combinations(g,2)]
 return chains_no_merge(closure,d)
def batch(i):
 edges=policies(D)[1];g=chains_no_merge(edges,D)
 n=[0,0,0];rem=[]
 for tail in combinations(range(i+1,66),3):
  ts=(i,)+tail
  n[0]+=1
  w=west(D,ts)
  if abelian(w):continue
  n[1]+=1
  if abelian(w+g):continue
  n[2]+=1
  if abelian(complete(edges,ts)):continue
  rem.append(ts)
 return n,rem
