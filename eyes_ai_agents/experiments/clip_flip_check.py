from clip_slope import *
def controls():
 rng=random.Random(2148)
 edges=policies(D)[1]
 results=[]
 for j in range(24):
  ts=sorted(rng.sample(range(66),4)) if j<12 else []
  extra=[(('E5',i+33),('W4',i+34+(i>=33))) for i in range(66) if i not in ts]
  h={(k,i):rng.randrange(83) for k,row in D.items() for i in range(1,len(row))}
  for group in components(edges+extra):
   for xy in group:h[xy]=h[group[0]]
  perm=rng.sample(range(83),83)
  moves=[(rng.choice([1,-1]) if j<12 else rng.randrange(1,83),rng.randrange(83)) for _ in perm]
  plant={};states={}
  for k,row in D.items():
   out=[row[0]];a,b=1,0
   for i in range(1,len(row)):
    states[k,i]=a
    x=h[k,i];out.append(perm[(a*x+b)%83]);s,t=moves[x]
    a,b=a*s%83,(b+a*t)%83
   plant[k]=out
  if j<12:assert scanflip(ts,plant,edges)==2
  else:
   v={}
   for g,l,r in zip(west(plant,[]),[33,66],[34,68]):
    v=add(v,affine(g,(states['W4',r]*pow(states['E5',l],-1,83))%83))
    assert v is not None
  results.append(sha(json.dumps([perm,moves,list(h.values()),ts]).encode()))
 return results
if __name__=="__main__":print(len(controls()))
