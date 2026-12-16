from clip_commute import *
from clip_stutter import sha
import itertools,random
def equations(groups):
 out=[]
 for g in groups:
  if len(g)<2:continue
  x,y=g[0]
  branches=[]
  for s in (1,-1):
   rows=[]
   for a,b in g[1:]:
    r={}
    for i,c in [(a,s),(b,-1),(x,-s),(y,1)]:r[i]=(r.get(i,0)+c)%83
    rows.append({j:z for j,z in r.items() if z})
   branches.append(rows)
  out.append(branches)
 return out
def add(basis,rows):
 basis=basis.copy()
 for r in rows:
  r=r.copy()
  while r:
   p=min(r);k=r.pop(p)
   if p not in basis:
    inv=pow(k,-1,83)
    basis[p]={x:z*inv%83 for x,z in r.items()};break
   for x,z in basis[p].items():
    w=(r.get(x,0)-k*z)%83
    if w:r[x]=w
    else:r.pop(x,None)
 # check if any rank forms coincide after substitution
 seen=set();reduced={}
 for p in sorted(basis,reverse=True):
  row={}
  for x,z in basis[p].items():
   if x not in reduced:row[x]=(row.get(x,0)-z)%83
   else:
    for y,c in reduced[x].items():row[y]=(row.get(y,0)-z*c)%83
  row={x:z for x,z in row.items() if z}
  f=tuple(sorted(row.items()))
  if f in seen or len(f)==1:return None
  reduced[p]=row;seen.add(f)
 return basis
def visit(basis,eq,i=0):
 if i==len(eq):return basis
 for rows in eq[i]:
  nx=add(basis,rows)
  if nx is None:continue
  ans=visit(nx,eq,i+1)
  if ans is not None:return ans
 return None
def scanflip(ts,d=D,edges=None):
 if edges is None:edges=policies(d)[1]
 gs=west(d,ts)
 extra=adjacent(edges,d)
 eq=equations(gs+extra)
 if visit({},eq) is None:return 0
 if visit({},eq+equations(complete(edges,ts,d))) is None:return 1
 return 2
if __name__=="__main__":
 for n in range(3):
  r=[ts for ts in itertools.combinations(range(66),n) if scanflip(ts)==2]
  print(n,len(r),r[:5],flush=True)
