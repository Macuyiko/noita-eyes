from clip_insert import *
def div(x,y):return x*pow(y,-1,83)%83
def norm(a,c,x):return div(x-a,c-a)
def generate(sp):
 i,v,j,w=sp[:4];r={x:z for x,z in enumerate(sp[7:]) if z>=0}
 gs=west(D,[])
 def put(q,x,z):
  if x in q:return q[x]==z
  if z in q.values():return False
  q[x]=z
  for g,s,t in zip(gs,(i,j),(v,w)):
   for l,h in g:
    if x==l and not put(q,h,(z*s+t)%83):return False
    if x==h and not put(q,l,div(z-t,s)):return False
  return True
 for h in range(83):
  q=r.copy()
  if not put(q,13,h):continue
  b=norm(q[6],q[64],h)
  if not put(q,46,(q[68]+b*(q[17]-q[68]))%83):continue
  if not put(q,41,div(q[72]-b*q[57],1-b)):continue
  d3=norm(q[68],q[17],h)
  d1=norm(q[41],q[57],q[23])
  yield 1,q,None
  if d1 not in (d3,(1-d3)%83):continue
  yield 2,q,None
  for d2 in {d3,(1-d3)%83}:
   if d2==b:continue
   u=q.copy()
   width=div(u[19]-u[44],d2-b)
   if not put(u,47,(u[44]-b*width)%83):continue
   if not put(u,48,(u[47]+width)%83):continue
   for d0 in {d3,(1-d3)%83}:
    z=u.copy()
    if not put(z,49,(z[6]+d0*(z[64]-z[6]))%83):continue
    yield 3,z,[d0,d1,d2,d3]
if __name__=="__main__":
 for sp in specs():
  r=list(generate(sp))
  if r:print(sp[0],sp[2],Counter(k for k,q,d in r))
