from clip_commute import *
from clip_stutter import replay,sha
import random

def controls(edges):
 rng=random.Random(2147)
 results=[]
 for i in range(32):
  ts=sorted(rng.sample(range(66),4))
  extra=[(('E5',j+33),('W4',j+34+(j>=33))) for j in range(66) if j not in ts]
  heads={(x,j):rng.randrange(83) for x,row in D.items() for j in range(1,len(row))}
  for group in components(edges+extra):
   for xy in group:heads[xy]=heads[group[0]]
  perm=rng.sample(range(83),83)
  # Half the plants use one wheel. Half use Z8 x Z10 plus a separate Z3.
  moves=[(rng.randrange(83),rng.randrange(8),rng.randrange(10),rng.randrange(3)) for _ in perm]
  plant={}
  for k,row in D.items():
   pos=[0]*4
   out=[row[0]]
   for j in range(1,len(row)):
    h=heads[k,j]
    if i<16:x=(h+pos[0])%83
    elif h<80:x=((h//10+pos[1])%8)*10+(h+pos[2])%10
    else:x=80+(h-80+pos[3])%3
    out.append(perm[x])
    pos=[v+w for v,w in zip(pos,moves[h])]
   plant[k]=out
  assert not abelian(west(plant,ts))
  assert not abelian(west(plant,ts)+chains_no_merge(edges,plant))
  gs=complete(edges,ts,plant)
  for _ in range(10):
   rng.shuffle(gs);assert not abelian(gs)
  if i<16:assert not contradiction(west(plant,ts)+chains(edges,plant))
  results.append(sha(json.dumps([ts,heads_as_lists(heads),perm,moves]).encode()))
 return results

def heads_as_lists(h):
 return [[x,j,v] for (x,j),v in sorted(h.items())]

def main():
 p=Path(__file__)
 edges=policies(D)[1];assert len(edges)==60
 raw=p.with_name("clip_pair.key.json").read_bytes()
 key=json.loads(raw);scores=[]
 for hide in (True,False):
  r={}
  for k,row in D.items():
   if hide:
    for i,h in enumerate(replay(key,row),1):r[k,i]=h
   else:
    o=0
    for i,x in enumerate(row[1:],1):
     h=(key["circle"].index(x)-o)%83;r[k,i]=h;o=(o+(1 if h else -16))%83
  scores.append([(x,y,kind) for x,y,kind,_ in edges if r[x]==r[y]])
 assert scores[0]==scores[1] and len(scores[0])==6
 opts=scan([],combinations(range(66),2))
 core=[e for e in edges if e[2]=="H5" and e[0][1] in (40,41,47,48,50,51)]
 assert len(core)==6 and len(opts)==11 and not scan(core,opts)
 rng=random.Random(2147)
 data=json.loads(p.with_name("clip_four.json").read_bytes())
 stats=[sum(row[0][i] for row in data) for i in range(3)]
 assert stats==[720720,111466,2351]
 rest=[ts for n,rs in data for ts in rs]
 assert len(rest)==51
 proofs=[]
 for ts in rest:
  gs=complete(edges,ts)
  for i in range(10):
   rng.shuffle(gs)
   clash=abelian(gs)
   if clash:
    proofs.append([ts,i,clash]);break
  else:raise ValueError(ts)
 files=[p]+[p.with_name(s) for s in ('clip_four.py','clip_four.json','clip_transfer.py','clip_commute.py','fresh_inputs.py','fresh_clock.py','clip_stutter.py')]
 out=dict(corpus=sha(C.read_bytes()),hashes={v.name:sha(v.read_bytes()) for v in files},key=sha(raw),
          coordinates="zero-based raw, edits relative to E5[33:99) against W4[34:67)+[68:101)",
          controls=controls(edges),scores=scores,core=core,two_candidates=opts,counts=stats,final_clashes=proofs)
 p.with_suffix('.json').write_text(json.dumps(out,indent=2))
 print(stats,len(proofs),len(out['controls']))
if __name__=='__main__':main()
