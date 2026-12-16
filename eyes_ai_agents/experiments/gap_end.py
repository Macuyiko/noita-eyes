from gap_next import *
def finish(word,dom):
 o=forward(word+(0,))
 h={j:o[j-25].index(dom[64].bit_length()-1) for j in (54,59)}
 def go(i,order,v,seq):
  if i==len(D['W1']):
   if matching(v):yield seq,v
   return
  c=D['W1'][i];allowed=v.get(c,ALL)
  if i in (84,89):allowed &= 1<<order[h[i-30]]
  if not allowed:return
  for u in range(2):
   if allowed.bit_count()==1:
    j=order.index(allowed.bit_length()-1)
    if j>=37 or colors[j]!=u:continue
    mask=allowed
   else:
    mask=allowed&sum(1<<order[j] for j,t in enumerate(colors) if t==u)
    if not mask:continue
   if mask.bit_count()==1 and any(x==mask and y!=c for y,x in v.items()):continue
   new=v|{c:mask}
   if i in (89,96,101) and not matching(new):continue
   yield from go(i+1,[order[j] for j in inv[u]],new,seq+(u,))
 yield from go(82,o[-1],dom,())
def rebuild(e,w,H,x,extra):
 vs=[]
 check(e,w,H,[x],vs)
 v=vs[0][1]
 o=forward(w+(0,))[-1]
 for i,u in enumerate(extra,52):
  c=D['W1'][i];pin=H[i-70] if 70<=i<81 else x[1] if i==64 else x[2] if i==81 else None
  mask=1<<o[pin] if pin!=None else sum(1<<o[j] for j,t in enumerate(colors) if t==u)
  v[c]=v.get(c,ALL)&mask
  o=[o[j] for j in inv[u]]
 assert matching(v)
 return v
