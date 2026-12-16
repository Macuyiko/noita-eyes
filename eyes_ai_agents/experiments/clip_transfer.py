from fresh_inputs import *
from clip_stutter import D
from itertools import combinations
def chains(edges,d):
 bylabel=defaultdict(list)
 idx={(u,v):i for i,(u,v,*_) in enumerate(edges)}
 adj=[]
 for i,((x,s),(y,t),*_) in enumerate(edges):
  bylabel[d[x][s],d[y][t]].append(i)
  j=idx.get(((x,s+1),(y,t+1)))
  if j is not None:adj.append((i,j))
 for ids in bylabel.values():adj.extend(zip(ids,ids[1:]))
 ret=[]
 for g in components(adj+[(i,i) for i in range(len(edges))]):
  ret.append(list(dict.fromkeys((d[edges[i][0][0]][edges[i][0][1]],d[edges[i][1][0]][edges[i][1][1]]) for i in g)))
 return ret

def west(d,omit):
 return [[(d['E5'][33+i],d['W4'][34+i+(i>=33)]) for i in g] for g in components([(i,i) for i in range(66) if i not in omit]+[(i,i+1) for i in range(65) if i!=32 and i not in omit and i+1 not in omit])]
def contradiction(gs):
 # Compact sparse exact Gaussian reduction on common distance variables.
 adj={}
 for i,g in enumerate(gs):
  for x,y in g:
   adj.setdefault(x,[]).append((y,i,1));adj.setdefault(y,[]).append((x,i,-1))
 seen=set();groups=[];basis={}
 def reduce(v):
  for p,r in basis.items():
   if v[p]:
    q=v[p]
    v=[(a-q*b)%83 for a,b in zip(v,r)]
  return v
 for a in adj:
  if a in seen:continue
  q=[a];vals={a:[0]*len(gs)};groups.append(vals)
  for x in q:
   for y,i,s in adj[x]:
    v=vals[x].copy();v[i]=(v[i]+s)%83
    if y not in vals:vals[y]=v;q.append(y)
    elif s==1 and vals[y]!=v:
     v=reduce([(u-w)%83 for u,w in zip(v,vals[y])])
     if any(v):
      j=next(j for j,k in enumerate(v) if k)
      z=pow(v[j],-1,83)
      basis[j]=[(k*z)%83 for k in v]
  seen.update(q)
 for vals in groups:
  found={}
  for x,v in vals.items():
   k=tuple(reduce(v))
   if k in found:return found[k],x
   found[k]=x
 return None
def scan(edges,opts,d=D):
 gs=[g for g in chains(edges,d) if len(g)>1]
 return [ts for ts in opts if not contradiction(west(d,ts)+gs)]
