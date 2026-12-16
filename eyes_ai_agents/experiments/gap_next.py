from gap_free import *
@lru_cache(maxsize=None)
def later(h,d,r,t):
 ans=[]
 for pre in product(range(2),repeat=5):
  for u,w in product(range(2),repeat=2):
   mid=[colors[i] if i!=None else 0 for i in h]
   mid[3],mid[6],mid[9]=u,u^d,w
   seq=(colors[r],)+pre+tuple(mid)+(colors[t],)
   o=forward(seq)
   if o[17][t]!=r or r in {o[i+6][h[i]] for i in (0,1,2,4)}:continue
   ans.append(seq)
 return ans
def bridge(p13,p64,p6):
 def walk(i,a,b,c,word):
  if i==64:
   yield word,a,b,c
   return
  for t in ((colors[b],) if i in (54,59) and b<37 else () if i in (54,59) else (0,1)):
   row=rows[t];yield from walk(i+1,row[a],row[b],row[c],word+(t,))
 yield from walk(52,p13,p64,p6,())
@lru_cache(maxsize=None)
def mov(seq):
 o=forward(seq)
 return o[10][4],[(i,inverse(o[i])) for i in [1,4]]
def run(e,w,H,d,x,v,stats):
 k,r,t,l,m=x
 a,b,c=[v[i].bit_length()-1 for i in (13,64,6)]
 assert all(v[i].bit_count()==1 for i in (13,64,6))
 o=forward(w+(0,))[-1]
 possible=later(tuple(H),d,r,t)
 for mid,A,B,C in bridge(o.index(a),o.index(b),o.index(c)):
  for seq in possible:
   if len({(i[9],i[15]) for i in (e[14:],w[9:],seq)})<2:continue
   goal,checks=mov(seq)
   if A!=goal:continue
   stats[13]+=1
   if any(j[h]>=37 or colors[j[h]]!=seq[i] for (i,j),h in zip(checks,(C,B))):continue
   stats[64]+=1
   extra=mid+seq
   dom=v.copy();order=o
   for i,z0 in enumerate(extra,52):
    card=D['W1'][i]
    pin=H[i-70] if 70<=i<81 else r if i==64 else t if i==81 else None
    mask=(1<<order[pin]) if pin!=None else sum(1<<order[j] for j,u in enumerate(colors) if u==z0)
    dom[card]=dom.get(card,ALL)&mask
    if not dom[card]:break
    order=[order[j] for j in inv[z0]]
   else:
    if matching(dom):yield extra,dom
if __name__=='__main__':
 path=Path(__file__).with_name('gap_free.json')
 data=json.loads(path.read_bytes())
 for rec,(H,d) in zip(data['results'],cores()):
  P=pool(H,d);stats=Counter();answers=[]
  for e,w,_ in rec['passed']:
   e=tuple(e);w=tuple(w);choices=[]
   check(e,w,H,P[e[10:],w[5:]],choices)
   assert choices
   for x,v in choices:
    for extra,dom in run(e,w,H,d,x,v,stats):
     answers.append((e,w,x,extra))
  print(len(answers),stats,flush=True)
  rec.update(future=answers,states=stats)
  del rec['passed']
 q=Path(__file__)
 data.update(dependency=sha(path.read_bytes()),script=sha(q.read_bytes()),coordinates='raw zero based E2[25,57) and W1[25,82)')
 q.with_suffix('.json').write_text(json.dumps(data))

