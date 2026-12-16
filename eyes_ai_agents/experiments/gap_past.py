from gap_free import *
reach=[[i for i,t in enumerate(colors) if t==k] for k in range(2)]
def back(dom,o,j,seq,stats):
 stats[j]+=1
 if not j:
  if matching(dom):yield seq,dom
  return
 c=D['E2'][j]
 for t in (0,1):
  available=dom.get(c,ALL)
  v=0
  for x in reach[t]:v|=1<<o[rows[t][x]]
  v &= available
  if not v:continue
  if v.bit_count()==1 and any(u==v and a!=c for a,u in dom.items()):continue
  yield from back(dom|{c:v},[o[i] for i in rows[t]],j-1,(t,)+seq,stats)
