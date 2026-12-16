from clip_binary import *
def canonical(values):
 return min(tuple(sorted(div(x,z) for x in values)) for z in values)
def compatible(ds):
 if len(ds)>3:return False
 if len(ds)<3:return True
 return canonical({(x-1)%83 for x in ds})==canonical({div(x,x-1) for x in ds})
def values(d,e):
 ds={d,e}
 if len(ds)==1:return range(2,83)
 return [f for f in range(2,83) if compatible(ds|{f})]
def check3(sp):
 i,v,j,w=sp[:4]
 graph={}
 for g,m,t in zip(west(D,[]),(i,j),(v,w)):
  for l,h in g:
   graph.setdefault(l,[]).append((h,m,t))
   graph.setdefault(h,[]).append((l,div(1,m),div(-t,m)))
 def put(r,x,z):
  if x in r:return r[x]==z
  if z in r.values():return False
  r[x]=z
  return all(put(r,y,(a*z+c)%83) for y,a,c in graph.get(x,()))
 for k,q,_ in generate(sp):
  if k!=1:continue
  b=norm(q[6],q[64],q[13])
  d3=norm(q[68],q[17],q[13])
  d1=norm(q[41],q[57],q[23])
  pool=values(d1,d3)
  for d2 in pool:
   if d2==b:continue
   u=q.copy()
   width=div(u[19]-u[44],d2-b)
   if not put(u,47,(u[44]-b*width)%83):continue
   if not put(u,48,(u[47]+width)%83):continue
   for d0 in pool:
    if not compatible({d0,d1,d2,d3}):continue
    z=u.copy()
    if not put(z,49,(z[6]+d0*(z[64]-z[6]))%83):continue
    yield z,[d0,d1,d2,d3]
if __name__=="__main__":
 for sp in specs():
  r=list(check3(sp))
  if r:print(sp[0],sp[2],len(r),[ds for q,ds in r[:4]])
