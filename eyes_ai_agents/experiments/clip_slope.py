from clip_flip import *
def affine(g,s):
 x,y=g[0]
 rows=[]
 for a,b in g[1:]:
  r={}
  for i,c in [(a,s),(b,-1),(x,-s),(y,1)]:r[i]=(r.get(i,0)+c)%83
  rows.append({j:z for j,z in r.items() if z})
 return rows
def check():
 g,h=west(D,[])
 left=[(i,add({},affine(g,i))) for i in range(1,83)]
 right=[(i,affine(h,i)) for i in range(1,83)]
 for i,m in left:
  if m is None:continue
  for j,e in right:
   b=add(m,e)
   if b is not None:yield i,j,b
if __name__=="__main__":
 r=list(check())
 print(len(r),[(i,j,len(b)) for i,j,b in r[:8]])
