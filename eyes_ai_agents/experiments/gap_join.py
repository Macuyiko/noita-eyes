from gap_fork import *
from gap_root import domains
from itertools import chain
def join():
 A,B=[json.loads(Path(__file__).with_name('gap_'+k+'.json').read_bytes())['results'] for k in ('fork','next')]
 for a,b in zip(A,B):
  for e,w,x,s in a['branch']:
   for ee,ww,xx,f in b['future']:
    if (ee,ww,xx)!=(e,w,x):continue
    v=rebuild(tuple(e),tuple(w),a['head'],x,tuple(f))
    for c,m in domains(D,'E1',s,True).items():v[c]=v.get(c,ALL)&m
    if all(v.values()) and matching(v):
     words=dict(E1=s,E2=e,W1=w+f)
     audit25(assign(v),words)
     yield v,words
if __name__=='__main__':
 for i,(v,words) in enumerate(join()):
  print(i,len(v),[v[c].bit_count() for c in [49,13,48,29,40,47,19,26,67]])
def visit(data,v,stats,target=None):
 # Move backward from 25 through 3, then follow the other side of the fork.
 def path(k,i,j,step,o,d,s):
  if i==j:
   yield o,d,s;return
  stats[k,i]+=1
  c=data[k][i];m=d.get(c,ALL)
  for t in (0,1):
   if step<0:order=[o[y] for y in rows[t]]
   else:order=o
   if m.bit_count()==1:
    x=order.index(m.bit_length()-1)
    if x>=37 or colors[x]!=t:continue
    mask=m
   else:
    mask=m&sum(1<<order[x] for x in range(37) if colors[x]==t)
    if not mask or (mask.bit_count()==1 and any(x==mask and y!=c for y,x in d.items())):continue
   if target is not None and not mask>>target.index(c)&1:continue
   nxt=order if step<0 else [order[y] for y in inv[t]]
   yield from path(k,i+step,j,step,nxt,d|{c:mask},s+(t,))
 for fork,d,pre in path('E2',24,2,-1,list(range(83)),v,()):
  for six,h,common in path('W3',3,6,1,fork,d,()):
   for _,a,u in path('W3',6,14,1,six,h,()):
    for ten,b,r in path('E3',6,10,1,six,a,()):
     for _,g,y in path('W2',6,14,1,six,b,()):
      for _,j,z in path('E3',10,14,1,ten,g,()):
       for _,l,t in path('E4',10,14,1,ten,j,()):
        for _,q,m in path('E2',2,0,-1,fork,l,()):
         if matching(q):
          early=m[::-1]
          yield early+pre[::-1],dict(W3=early+common+u,W2=early+common+y,E3=early+common+r+z,E4=early+common+r+t),q
def control(v,seed):
 rng=random.Random(seed)
 first,d=next(back(v,list(range(83)),24,(),Counter()),(None,None))
 if first is None:return
 deck=assign(d)
 o=list(range(83))
 for t in reversed(first[2:]):o=[o[y] for y in rows[t]]
 data=dict(D);trie={}
 for k in ('W3','W2','E3','E4'):
  order=o[:];data[k]=[None]*3
  for i in range(3,14):
   key=(i,'six' if i<6 else 'four' if i<10 and k in ('E3','E4') else k)
   j=trie.setdefault(key,rng.randrange(37))
   data[k].append(deck[order[j]])
   order=[order[y] for y in inv[colors[j]]]
 assert next(visit(data,v,Counter(),deck))[0]==first
 return sha(json.dumps([deck,trie_to_list(trie)]).encode())
def trie_to_list(t):return list(t.items())
def solve_all():
 for k in ('W2','E3','W3','E4','W4','E5'):assert D[k][1:6]==D['W3'][1:6]
 for k in ('E4','W4','E5'):assert D[k][1:10]==D['E3'][1:10] and D[k][1:14]==D['E4'][1:14]
 for k in ('E1','W1'):assert D[k][1:25]==D['E2'][1:25]
 stats=Counter();answers=[];controls=[];joins=[];state=Counter();total=0;roots=[]
 for i,(v,words) in enumerate(join()):
  controls.append(control(v,2155+i))
  joins.append(sha(json.dumps(words,sort_keys=True).encode()))
  for first,other,q in visit(D,v,stats):
   deck=assign(q)
   for t in reversed(first):deck=[deck[j] for j in rows[t]]
   allwords={k:list(first)+s for k,s in words.items()}|other
   allwords['W4']=allwords['E5']=other['E4']
   verify(deck,allwords)
   total+=1
   if i not in roots:
    roots.append(i);answers.append(dict(deck=deck,words=allwords,sha=sha(json.dumps([deck,rows,colors]).encode())))
   extend(q,first,allwords,state)
  print(i,total,sum(stats.values()),state,flush=True)
  assert sum(stats.values())<5000000
 print(stats)
 path=Path(__file__)
 deps={k:sha(path.with_name('gap_'+k+'.json').read_bytes()) for k in ('fork','next')}
 path.with_suffix('.json').write_text(json.dumps(dict(deps=deps,script=sha(path.read_bytes()),corpus=sha(C.read_bytes()),coordinates='raw zero based E1[1,50) E2[1,57) W1[1,82) six others [1,14)',controls=controls,joins=joins,samples=answers,indices=roots,total=total,extensions=state,states={str(k):n for k,n in stats.items()}),indent=2))
def extend(q,first,words,state):
 assert D['W4'][1:21]==D['E4'][1:21]==D['E5'][1:21]
 root=list(range(83))
 for t in reversed(first):root=[root[j] for j in rows[t]]
 oo={}
 for k in ('E3','W3','W2','E4'):
  o=root
  for t in words[k]:o=[o[j] for j in inv[t]]
  oo[k]=o
 for k in ('E3','W3'):
  j=oo[k].index(q[67].bit_length()-1)
  assert q[67].bit_count()==1
  if j>=37:return
  state[k]+=1
 def step(idx,v):
  if idx==4:return True
  k=('E4','W2','E3','W3')[idx]
  for _,u in grow(D[k],14,21,v,oo[k],Counter()):
   state[k+'21']+=1
   if step(idx+1,u):return True
  return False
 if step(0,q):state['all']+=1
if __name__=='__main__':solve_all()
