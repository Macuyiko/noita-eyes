from gap_one import *
def grow(data,start,end,v,o,counts,seq=()):
 counts[start]+=1
 if start==end:
  if matching(v):yield seq,v
  return
 c=data[start];allowed=v.get(c,ALL)
 if allowed.bit_count()==1:
  j=o.index(allowed.bit_length()-1)
  if j>=37:return
  t=colors[j]
  yield from grow(data,start+1,end,v,[o[j] for j in inv[t]],counts,seq+(t,))
  return
 for t in (0,1):
  mask=allowed&sum(1<<o[j] for j,u in enumerate(colors) if t==u)
  if not mask or (mask.bit_count()==1 and any(x==mask and y!=c for y,x in v.items())):continue
  yield from grow(data,start+1,end,v|{c:mask},[o[j] for j in inv[t]],counts,seq+(t,))
def plant(v,rng):
 deck=assign(v);o=list(range(83));data=[None]*25;seq=[]
 for i in range(25,50):
  j=o.index(deck.index(D['W1'][i]))
  if i in (25,26,27,28,33,34,35,36):
   j=rng.choice([a for a in range(37) if a!=j and colors[a]==colors[j]])
  data.append(deck[o[j]])
  t=colors[j];seq.append(t);o=[o[a] for a in inv[t]]
 assert any(s==tuple(seq) and all(m>>deck.index(c)&1 for c,m in d.items()) for s,d in grow(data,25,50,v,list(range(83)),Counter()))
 return sha(json.dumps([deck,seq]).encode())
def audit25(deck,words):
 assert sorted(deck)==list(range(83))
 hh={}
 for k,word in words.items():
  d=deck[:]
  for i,t in enumerate(word,25):
   x=d.index(D[k][i]);assert x<37 and colors[x]==t
   hh[k,i]=x
   nxt=[None]*83
   for a,b in enumerate(rows[t]):nxt[b]=d[a]
   d=nxt
 assert all(hh[x]==hh[y] for x,y in edges if x in hh and y in hh)
def main():
 path=Path(__file__).with_name('gap_free.json')
 data=json.loads(path.read_bytes());rng=random.Random(2155)
 for rec,(H,d) in zip(data['results'],cores()):
  P=pool(H,d);stats=Counter();answers=[];controls=[];visited=0
  for i,(e,w,_) in enumerate(rec['passed']):
   e=tuple(e);w=tuple(w);choices=[]
   check(e,w,H,P[e[10:],w[5:]],choices)
   assert choices
   for x,v in choices:
    if i%100==0:controls.append(plant(v,rng))
    visited+=1
    for seq,dom in grow(D['E1'],25,50,v,list(range(83)),stats):
     deck=assign(dom)
     audit25(deck,dict(E2=e,W1=w,E1=seq))
     answers.append((e,w,x,seq))
   assert sum(stats.values())<5000000
  print(len(answers),visited,stats,flush=True)
  rec.update(branch=answers,states=stats,controls=controls,visited=visited)
  del rec['passed']
 q=Path(__file__)
 data.update(dependency=sha(path.read_bytes()),script=sha(q.read_bytes()),coordinates='raw zero based E2[25,57) W1[25,52) E1[25,50)')
 q.with_suffix('.json').write_text(json.dumps(data))
if __name__=='__main__':main()
