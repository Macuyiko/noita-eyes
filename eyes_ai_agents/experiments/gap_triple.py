from gap_join import *
def split(q,first,words,stats):
 o=list(range(83))
 for t in reversed(first):o=[o[j] for j in rows[t]]
 for t in words['E4']:o=[o[j] for j in inv[t]]
 for seq,v in grow(D['E4'],14,21,q,o,Counter()):
  stats[20]+=1
  t=o
  for u in seq:t=[t[j] for j in inv[u]]
  # Each of these branches must emit its requested card at the next
  # read after the fork. Forget the card at 21, allow either shuffle.
  def allowed(c):
   return any(t[inv[k][i]]==v[c].bit_length()-1 for k in (0,1) for i in range(37))
  assert v[44].bit_count()==v[21].bit_count()==1
  if not (allowed(44) and allowed(21)):continue
  stats[22]+=1
  for _,x in grow(D['W4'],21,25,v,t,Counter()):
   stats['W4']+=1
   for _,y in grow(D['E4'],21,25,x,t,Counter()):
    stats['E4']+=1
    for _,z in grow(D['E5'],21,25,y,t,Counter()):
     stats['E5']+=1
     return True
 return False
if __name__=='__main__':
 stats=Counter()
 for i,(v,words) in enumerate(join()):
  if i not in (0,9):continue
  for first,other,q in visit(D,v,Counter()):
   if split(q,first,other,stats):stats['possible']+=1
  print(i,stats,flush=True)
