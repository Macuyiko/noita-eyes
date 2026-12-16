from clip_delay import *
def shapes(ts):
 idx=np.arange(66);coeff=np.stack([np.ones(66,dtype=np.int16),idx>=J,*[idx>t for t in ts]],axis=1)
 eq,ne,maps=constraints(-1,ts)
 eq=eq@coeff;ne=ne@coeff
 if (~ne.any(axis=1)).any():return None
 return eq,ne,maps,coeff
def build(s,h,special,t,secs=4):
 from ortools.sat.python import cp_model as cp
 m=cp.CpModel()
 r=[m.new_int_var(0,82,"") for _ in range(83)]
 m.add_all_different(r)
 def mod(x):
  v=m.new_int_var(0,82,"")
  m.add(v==x+83*m.new_bool_var(""));return v
 slots={}
 for k,n in [('W4',101),('E5',99)]:
  o=0
  for i in range(1,n):
   x=D[k][i];prev=D[k][i-1]
   p=mod(r[prev]-o);v=mod(r[x]-o)
   bit=m.new_bool_var("")
   m.add(p<v).only_enforce_if(bit);m.add(p>v).only_enforce_if(~bit)
   slots[k,i]=v-bit
   if k==special and i==t:
    m.add(v-bit==0);o=(o+h)%83
   else:
    m.add(v-bit!=0);o=(o+s)%83
 for i in range(66):
  u=slots["E5",33+i];v=slots["W4",34+i+(i>=33)]
  if i in (3,26):m.add(u!=v)
  else:m.add(u==v)
 sol=cp.CpSolver();sol.parameters.max_time_in_seconds=secs;sol.parameters.num_search_workers=12
 status=sol.solve(m)
 print(s,h,special,t,sol.status_name(status),sol.wall_time,flush=True)
 if status in [cp.OPTIMAL,cp.FEASIBLE]:
  return dict(table=[int(h)]+[int(s)]*81,circle=sorted(range(83),key=lambda j:sol.value(r[j])),special=[special,t])
def check():
 from clip_unbound import a,b
 from clip_delay_two import check as short
 p=Path(__file__);raw=p.with_name('clip_pair.key.json').read_bytes()
 key=json.loads(raw);c=key["circle"];tab=key["table"]
 assert tab==[67]+[1]*81
 assert [t for t in range(66) if short(t)=='cycle']==[38,39]
 reports={}
 for hide in (True,False):
  reads={}
  for k,row in D.items():
   if hide:reads[k]=replay(key,row)
   else:
    o=0;hs=[];out=[row[0]]
    for x in row[1:]:
     h=(c.index(x)-o)%83;hs.append(h);o=(o+tab[0 if h==0 else 1])%83
    o=0
    for h in hs:
     out.append(c[(o+h)%83]);o=(o+(-16 if h==0 else 1))%83
    assert out==row
    reads[k]=hs
  east=reads['E5'][32:98];west=reads['W4'][33:100]
  changes=[[33+i,34+i+int(i>=33),h,west[i+(i>=33)]] for i,h in enumerate(east) if h!=west[i+(i>=33)]]
  assert [r[:2] for r in changes]==[[36,37],[59,60]]
  assert [(k,i) for k,n in [('W4',101),('E5',99)] for i,h in enumerate(reads[k][:n-1],1) if h==0]==[('W4',21)]
  reports['hidden' if hide else 'ordinary']=dict(changes=changes,local_indices=len(set(east+west)),full_indices=len(set(sum(reads.values(),[]))))
 print(reports)
 files=[p,p.with_name('clip_delay.py'),p.with_name('clip_delay_two.py'),p.with_name('clip_stutter.py')]
 p.with_suffix('.json').write_text(json.dumps(dict(corpus=sha(C.read_bytes()),key=sha(raw),hashes={v.name:sha(v.read_bytes()) for v in files},coordinates="raw zero based E5[33:99) against W4[34:67)+[68:101)",replays=reports),indent=2))
if __name__=="__main__":check()
