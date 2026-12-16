from gap_end import *
from gap_past import back
def assign(dom):
 m={}
 def put(x,seen):
  bits=dom[x]
  while bits:
   y=bits&-bits;bits-=y
   if y in seen:continue
   seen.add(y)
   if y not in m or put(m[y],seen):m[y]=x;return True
  return False
 assert all(put(x,set()) for x in sorted(dom,key=lambda i:dom[i].bit_count()))
 free=iter(sorted(set(range(83))-set(m.values())))
 return [m[1<<i] if (1<<i) in m else next(free) for i in range(83)]
def verify(deck,words):
 assert sorted(deck)==list(range(83))
 hh={}
 for k,word in words.items():
  d=deck[:]
  for i,t in enumerate(word,1):
   x=d.index(D[k][i]);assert x<37 and colors[x]==t
   hh[k,i]=x
   nxt=[None]*83
   for a,b in enumerate(rows[t]):nxt[b]=d[a]
   d=nxt
 assert all(hh[x]==hh[y] for x,y in edges if x in hh and y in hh)
 for j in (-6,0,1,2,4,5,7,8,10,11):
  assert len({hh[k,s+j] for k,s in starts if (k,s+j) in hh})==1
 return len(set(hh.values()))
def solve(rec):
 stats=Counter()
 for i,(e,w,x,extra) in enumerate(rec['future']):
  e=tuple(e);w=tuple(w);extra=tuple(extra)
  dom=rebuild(e,w,rec['head'],x,extra)
  early=next(back(dom,list(range(83)),24,(),stats),None)
  if not early:continue
  first,m=early
  for seq,v in finish(w+extra,m):
   deck=assign(v)
   for t in reversed(first):deck=[deck[j] for j in rows[t]]
   words={'E2':first+e,'W1':first+w+extra+seq}
   used=verify(deck,words)
   return dict(index=i,used=used,deck=deck,words=words,sha=sha(json.dumps([deck,rows,colors]).encode()))
if __name__=='__main__':
 path=Path(__file__).with_name('gap_next.json')
 results=[]
 for rec in json.loads(path.read_bytes())['results']:
  key=solve(rec);print(key and (key['index'],key['used']),flush=True);results.append(key)
 q=Path(__file__)
 q.with_suffix('.json').write_text(json.dumps(dict(dependency=sha(path.read_bytes()),keys=results,rows=rows,colors=colors,script=sha(q.read_bytes()),corpus=sha(C.read_bytes()),coordinates='raw zero based E2[1,57) and W1[1,103)'),indent=2))
