from clip_insert import *
def mul(a,b):return (a[0]*b[0]%83,(a[1]+a[0]*b[1])%83)
def rev(a):
 m=pow(a[0],-1,83)
 return m,-a[1]*m%83
def val(a,h):return (a[0]*h+a[1])%83
def plants(n=32):
 rng=random.Random(2149)
 out=[]
 for j in range(n):
  while True:
   t=rng.randrange(83)
   normal,trigger=[(rng.randrange(1,83),rng.randrange(83)) for _ in range(2)]
   def step(h):return trigger if h==t else normal
   if val(rev(trigger),t)==t:continue
   pool=[t]
   for h in rng.sample(range(83),83):
    if h in pool:continue
    q=pool+[h]
    if set(q).isdisjoint(val(rev(step(k)),k) for k in q):pool=q
   if len(pool)>15:break
  e=rng.choices(pool,k=78);w=rng.choices(pool,k=13)+e[12:45]+[t if j%2 else rng.choice(pool[1:])]+e[45:]
  w[2]=t;e[5]=t
  def make(word):
   deck=(1,0);states=[];row=[]
   for h in word:
    states.append(deck);row.append(val(deck,h));deck=mul(deck,step(h))
   return states,row
  sw,rw=make(w);se,re=make(e)
  pre=sw[46];Q=rev(pre)
  perm=rng.sample(range(83),83)
  data={'W4':[None]*21+[perm[h] for h in rw],'E5':[None]*21+[perm[h] for h in re]}
  R=mul(mul(Q,mul(sw[13],rev(se[12]))),pre)
  T=mul(mul(Q,mul(sw[47],rev(se[45]))),pre)
  c=step(w[46]);assert mul(T,rev(R))==c
  f=trigger if j%2==0 else normal
  ranks=[val(Q,perm.index(x)) for x in range(83)]
  sp=[*R,*T,f[0],f[0],f[1]]+ranks
  stats,hits=run(data,[sp],0)
  assert not stats[0][3]
  expected=''.join(str(int(x==t)) for x in w[:46][::-1]+e[:12][::-1]+w[47:])
  assert any(r[3]==t and r[4]==expected for r in hits),(j,stats)
  out.append(sha(json.dumps([sp,trigger,normal,w,e,t]).encode()))
 return out
if __name__=="__main__":print(len(plants()))
