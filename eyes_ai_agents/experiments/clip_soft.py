from concurrent.futures import ThreadPoolExecutor
from clip_insert import *
def sub(z):
 i,g=z
 r,h=run(D,[list(specs())[i]],g,1500000000)
 return i,r[0],h
from clip_insert_check import plants
if __name__=="__main__":
 rows=list(specs())
 assert D['W4'][1:21]==D['E5'][1:21]
 allpairs={(i,j):b for i,j,b in check()}
 assert len(rows)==len(allpairs)==28
 giant=max(components(sum(west(D,[]),[])),key=len)
 for row in rows:
  i,v,j,w=row[:4]
  b=allpairs[i,j]
  assert len(b)==53 and len(giant)==37
  # The other fourteen components have one free variable each once
  # the two intercepts are fixed by the giant. Check the giant directly.
  reduced={}
  for k in sorted(b,reverse=True):
   form={}
   for x,z in b[k].items():
    for y,c in reduced.get(x,{x:1}).items():form[y]=(form.get(y,0)-z*c)%83
   reduced[k]=form
  # Check that all giant rank forms lie on the affine line through 5,6.
  def vec(x):return reduced.get(x,{x:1})
  for x in giant:
   a=row[7+x]
   assert a>=0 and all((vec(x).get(y,0)-(1-a)*vec(5).get(y,0)-a*vec(6).get(y,0))%83==0 for y in range(83))
  assert row[7+5]==0 and row[7+6]==1
 ctrls=plants()
 runs={}
 for g in (4,5):
  with ThreadPoolExecutor(12) as pool:
   results=list(pool.map(sub,[(i,g) for i in range(len(rows))]))
  assert not any(r[3] for i,r,h in results)
  if g==4:assert not any(r[2] for i,r,h in results)
  runs[g]=results
  print(g,sum(x[1][1] for x in results),sum(x[1][4] for x in results),sum(x[1][2] for x in results),flush=True)
 f=Path(__file__)
 files=[f,p,p.with_suffix('.c'),source]+[f.with_name('clip_'+a+'.py') for a in ('insert_check','slope','flip','transfer','commute','pack')]
 report=dict(corpus=sha(C.read_bytes()),hashes={v.name:sha(v.read_bytes()) for v in files},coordinates="Raw zero based E5[21:99) W4[21:101), common entry. Extra W4 raw67.",controls=ctrls,results=runs)
 f.with_suffix('.json').write_text(json.dumps(report,indent=2))
