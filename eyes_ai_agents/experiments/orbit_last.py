from orbit_null import *
import orbit_null
p=Path(__file__)
def change(o,sub):
 repl={v:k for k,v in sub.items()}
 out=[];source=set(sub)
 for x in o:
  if x in repl:out.append(repl[x])
  elif x in source:
   while x in sub:x=sub[x]
   out.append(x)
  else:out.append(x)
 assert len(set(out))==83
 return out
def one(job):
 key,vals=job;passing=[]
 for j,o in short:
  r=change(o,dict(zip(last,vals)))
  for side in (0,1):
   if gate(r,side) and basic(r,side):passing.append((j,side))
 return key,vals,passing
last=[16,42,26,67];available=sorted(set(range(83))-flat(A)-bc)
src=p.with_name('orbit_null.json').read_bytes()
short=[(i,o) for i,o in enumerate(orders()) if i in next(v['basic'] for v in json.loads(src)['results'] if v['name']=='target')]
if __name__=='__main__':
 assert len(available)==68 and len(short)==13
 jobs=[('one'+str(i),last[:i]+[x]+last[i+1:]) for i in range(4) for x in available if x not in last or x==last[i]]
 rng=random.Random(2161)
 for tag in ['any','lead']:
  for _ in range(1024):
   if tag=='any':r=rng.sample(available,4)
   else:
    while True:
     r=[rng.choice([x for x in available if x//25==a//25]) for a in last]
     if len(set(r))==4:break
   jobs.append((tag,r))
 jobs.extend(("perm",x) for x in itertools.permutations(last))
 with ProcessPoolExecutor(max_workers=8) as pool:
  results=list(pool.map(one,jobs,chunksize=8))
 for name in sorted(set(x[0] for x in jobs)):
  print(name,Counter(len(h) for t,v,h in results if t==name))
 p.with_suffix('.json').write_text(json.dumps(dict(results=results,script=sha(p.read_bytes()),dependency=sha(src),corpus=sha(C.read_bytes()),seed=2161,coordinates='raw E2 45/80 W1 40/70 offset 11, conditioned on 15 labels')))
