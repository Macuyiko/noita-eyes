"""Necessary initial-deck AC and exact single-slot matching; no key fitting."""
import collections,importlib.util,itertools,json,time
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('matching_filter',ROOT/'experiments/naugam_transport_hall/audit.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
def tables(rec):
 p=rec['param'][0];pairs=list(itertools.combinations(range(p),2));bits=np.unpackbits(np.frombuffer((HERE/(rec['name']+'.bin')).read_bytes(),dtype=np.uint8),bitorder='little').reshape(len(pairs),rec['stride']*8)[:,:p*p].reshape(len(pairs),p,p)
 relations={}
 for i,(a,b)in enumerate(pairs):
  for x,y,array in [(a,b,bits[i]),(b,a,bits[i].T)]:relations[x,y]=(i,[int.from_bytes(row.tobytes(),'little')for row in np.packbits(array,axis=1,bitorder='little')])
 return relations
def apply(rec,key=None):
 start=time.monotonic();p=rec['param'][0];relations=tables(rec);domains=rec['single'].copy();trace=[];rounds=0;reason=None
 while True:
  rounds+=1;queue=collections.deque(relations);active=set(relations)
  while queue:
   a,b=queue.popleft();active.remove((a,b));index,rows=relations[a,b];before=domains[a];after=0
   for value in range(p):
    if before>>value&1 and rows[value]&domains[b]:after|=1<<value
   if after==before:continue
   trace.append(dict(kind='arc',a=a,b=b,pair=index,before=before,other=domains[b],after=after));domains[a]=after
   if not after:reason=dict(kind='empty_arc',card=a,pair=index);break
   for c in range(p):
    if c not in [a,b]and(c,a)not in active:queue.append((c,a));active.add((c,a))
  if reason:break
  filtered=M.filter_edges(domains,p)
  if filtered is None:reason=dict(kind='no_root_matching',domains=domains.copy());break
  if filtered==domains:break
  trace.append(dict(kind='matching',before=domains.copy(),after=filtered));domains=filtered
  if key is not None:assert all(domains[c]>>key.index(c)&1 for c in range(p))
 if key is not None:assert reason is None and all(domains[c]>>key.index(c)&1 for c in range(p))
 return dict(name=rec['name'],consistent=reason is None,reason=reason,initial_domain_mass=sum(x.bit_count()for x in rec['single']),final_domain_mass=sum(x.bit_count()for x in domains),singletons=sum(x.bit_count()==1 for x in domains),domains=domains,trace=trace,used_pairs=sorted({r['pair']for r in trace if r['kind']=='arc'}),rounds=rounds,seconds=time.monotonic()-start)
def main():
 result=json.loads((HERE/'result.json').read_text());sources=json.loads((HERE/'sources.json').read_text());out=[]
 for rec,key in [(r,s['key'])for r,s in zip(result['controls'],sources)]+[(r,None)for r in result['actual'].values()]:
  assert rec['complete'];record=apply(rec,key);out.append(record);print(record['name'],record['consistent'],record['initial_domain_mass'],'->',record['final_domain_mass'],'usedpairs',len(record['used_pairs']),flush=True)
 (HERE/'filter.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
