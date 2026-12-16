from clip_three import *
def triples(vs,m):
 # Distinct ratios must fit in three elements, sharing at least one.
 a,b=vs
 assert len(a)==len(b)==2
 shapes=set()
 for x in a:
  for y in b:
   union = a | {z*div(x,y)%83 for z in b}
   assert len(union)==3
   for z in union:shapes.add(tuple(sorted(v*div(m,z)%83 for v in union)))
 return sorted(shapes)
def ext(sp,r,d):
 i,v,j,w=sp[:4];m=div(j,i)
 y=[6,41,47,68];z=[64,57,48,17];ends=[16,42,26,67]
 b=norm(r[6],r[64],r[13])
 ss=triples([{(x-1)%83 for x in d},{div(x,x-1) for x in d}],m)
 for a in range(83):
  if a in r.values():continue
  q=r.copy()
  f=(q[72]+norm(q[13],q[10],a)*(q[5]-q[72]))%83
  if f in r.values() or f==a:continue
  q[16]=a;q[42]=f
  q[53]=(f*j+w)%83;q[24]=(q[53]*i+v)%83
  if len(set(q.values()))!=len(q):continue
  vec=[div(norm(q[x],q[k],q[u])-b,dist) for x,k,u,dist in zip(y,z,ends,d)]
  for slopes in ss:
   for c in slopes:
    if all(t*div(c,vec[0])%83 in slopes for t in vec):
     yield q,slopes,vec
if __name__=="__main__":
 for sp in specs():
  for r,d in check3(sp):
   out=list(ext(sp,r,d))
   print(sp[:4],d,len(out),[v[1:] for v in out[:3]])

