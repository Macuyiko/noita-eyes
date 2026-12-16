from pair_seed_calendar import rng,shuffled
from gap_bridge import D,edges,sha,Path,random,json
from concurrent.futures import ThreadPoolExecutor,as_completed
from collections import Counter
import subprocess,os,sys,time
p=Path(__file__)
exe=Path(os.environ['TEMP'])/'orbit_seed.exe'
L=[64,6,41,57,47,48,68,17,5,10,62,49,13,72,23,44,19,46,67,40,42,16,21,26,63,79,4,37,66,60]
def deck(seed,d):
 a=shuffled(83,rng(seed))
 return [a.index(i) for i in range(83)] if d else a
def direct(o,labels):
 # No distance sieve. Enumerate each stride, start after the anchor,
 # then all lengths that could include exactly the required B labels.
 p=[o.index(x) for x in labels];out=set()
 for m in range(1,42):
  q=[(x-p[0])*m%83 for x in p]
  for f in range(1,min(q[11:18])+1):
   for last in range(max(q[11:18]),83):
    if any(f<=x<=last for x in q[:11]):continue
    a=[x if x<f else x-last+f-1 for x in q[:11]]
    n=last-f+1
    if len({(a[i+1]-a[i])%(83-n) for i in (0,2,4,6)})!=1:continue
    if {(f<=q[i]<=last) for i in range(18,24)}=={True,False}:continue
    if any((f<=q[i]<=last)!=(f<=q[i+1]<=last) for i in (24,26,28)):continue
    t=[(q[j]-q[i])%n for i,j in [(11,12),(13,14),(15,16),(17,12)]]
    if set(t)=={t[0],t[3]}:out.add((m,f,n))
 return out
def scan(a,b,labels=None):
 args=[exe,str(a),str(b)]
 if labels:args.append(bytes(labels).hex())
 counts={};hits=[];ds=None
 for line in subprocess.check_output(args,text=True).splitlines():
  tag,*rest=line.split()
  if tag=='D':ds=list(bytes.fromhex(rest[0]))
  elif tag=='S':counts[int(rest[0])]=list(map(int,rest[1:]))
  else:assert tag=='H';hits.append(tuple(map(int,rest)))
 assert len(counts)==2
 return counts,hits,ds
def controls():
 z=json.loads(p.with_name('orbit_open.json').read_bytes())['key']
 base=z['deck'];pr=random.Random(2159);cases=[]
 for seed in [0,1,2,2147483647,2147483648,4294967295,1792547164]+pr.sample(range(2**32),19):
  d=len(cases)%2;m=pr.randrange(1,42);f=pr.randrange(83)
  o=deck(seed,d)
  rename={c:o[(f+i*pow(m,-1,83))%83] for i,c in enumerate(base)}
  labels=[rename[x] for x in L]
  st,h,ds=scan(seed,seed+1,labels)
  assert ds==deck(seed,0)
  for direction in (0,1):
   want=direct(deck(seed,direction),labels)
   got={(u,v,n) for s,t,u,v,n in h if t==direction}
   assert want==got,(want,got)
   if direction==d:assert (m,(-base.index(64))%83,41) in got
  cases.append([seed,d,m,f,sha(bytes(labels)),h])
 return cases
if __name__=='__main__':
 cases=controls();print('controls',len(cases),flush=True)
 total=[[0]*6 for _ in range(2)];hits=[]
 stop=1<<32 if '--full' in sys.argv else 1<<24
 step=1<<24;start=time.time()
 with ThreadPoolExecutor(max_workers=16) as pool:
  tasks=[pool.submit(scan,a,min(stop,a+step)) for a in range(0,stop,step)]
  for i,t in enumerate(as_completed(tasks),1):
   counts,h,_=t.result();hits+=h
   for d in (0,1):total[d]=[a+b for a,b in zip(total[d],counts[d])]
   if i%32==0 or i==len(tasks):print(i,len(tasks),round(time.time()-start,1),len(hits),flush=True)
 verified=[]
 for s,d,m,f,n in hits:
  if (m,f,n) in direct(deck(s,d),L):verified.append([s,d,m,f,n,sha(bytes(deck(s,d)))])
 print(total,verified[:8],flush=True)
 files=[p,p.with_suffix('.c'),exe,p.with_name('pair_seed_calendar.py'),p.with_name('orbit_open.json'),Path('data/corpus.json')]
 result=dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='N2158 raw0 or raw1; four starts 45,80 E2 and 40,70 W1',seeds=[0,stop],stages=['two lengths','arc','B distances','cuts','B41','unit'],counts=total,controls=cases,hits=sorted(hits),verified=sorted(verified))
 p.with_suffix('.json').write_text(json.dumps(result,indent=1))
