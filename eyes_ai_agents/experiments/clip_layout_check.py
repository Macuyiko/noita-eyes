from clip_pack import *
from clip_flip_check import controls
from collections import Counter
p=Path(__file__)
def verify_layout(gs,r):
 assert len(set(r.values()))==len(r) and all(0<=v<83 for v in r.values())
 for g in gs:
  if len(g)<2:continue
  (x,y),(a,b)=g[:2]
  s=(r[b]-r[y])*pow((r[a]-r[x])%83,-1,83)%83
  assert s and all((r[v]-r[y]-s*(r[u]-r[x]))%83==0 for u,v in g)
def main():
 edges=policies(D)[1]
 gs=complete(edges,())
 trips=[g for g in gs if len(g)==3]
 assert len(trips)==9
 records=[]
 for i,j,b in check():
  west_only=pack(i,j,b,[])
  assert isinstance(west_only,dict)
  verify_layout(west(D,()),west_only)
  combined=pack(i,j,b,trips)
  assert combined!='cap'
  if combined is not None:verify_layout(gs,combined)
  records.append(dict(before=i,after=j,insertion=j*pow(i,-1,83)%83,west=west_only,combined=combined))
 assert len(records)==28 and sum(r['combined'] is not None for r in records)==27
 assert [r['insertion'] for r in records if r['before']==r['after']]==[1]
 two=[ts for ts in combinations(range(66),2) if visit({},equations(west(D,ts))) is not None]
 assert len(two)==11
 for n in (3,4):assert json.loads(p.with_name(f"clip_flip{n}.json").read_bytes())==[]
 files=[p]+[p.with_name(name+'.py') for name in ('clip_flip','clip_flip3','clip_flip4','clip_slope','clip_pack','clip_flip_check','clip_commute','clip_transfer','clip_stutter','fresh_inputs','fresh_clock')]
 out=dict(hashes={v.name:sha(v.read_bytes()) for v in files},corpus=sha(C.read_bytes()),plants=controls(),coordinates="raw zero based E5[33:99) against W4[34:67)+[68:101). Two-edit positions relative to E5[33].",flip_two_west_only=two,flip_four_checked=720720,layouts=records)
 p.with_suffix('.json').write_text(json.dumps(out))
 print(len(records),len(set(r['insertion'] for r in records if r['combined'] is not None)),len(out['plants']))
if __name__=="__main__":main()
