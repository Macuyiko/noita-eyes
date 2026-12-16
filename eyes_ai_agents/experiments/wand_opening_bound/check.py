import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text());s=json.loads((P/'source.json').read_text())
assert r['input_sha256']==sha(ROOT/'data/corpus.json') and r['code_sha256']==sha(P/'run.py')
assert r['plan_sha256']==s['plan_sha256']==sha(P/'PLAN.md') and r['source_receipt_sha256']==sha(P/'source.json')
assert s['sha256']==sha(P/'alphabets.lua') and s['code_sha256']==sha(P/'fetch.py') and s['status']==200
for name,h in r['source_hashes'].items():assert h==sha(ROOT/'experiments/community_wand_source/source/wandstreaming'/name)
c=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,c.values()))==1036
assert r['first_outputs']=={name:a[0] for name,a in c.items()}
assert r['alphabet']=='abcdefghijklmnopqrstuvwxyz0123456789' and r['value_range']==[0,35]
# Independent two-panel certificate: subtracting the same K preserves difference.
lo=min(c,key=lambda n:c[n][0]);hi=max(c,key=lambda n:c[n][0])
assert (lo,c[lo][0],hi,c[hi][0])==('E4',27,'W1',80)
assert c[hi][0]-c[lo][0]==r['observed_span']==53>r['allowed_span']==35
assert r['required_offset_interval']==[45,27] and r['possible_offsets']==[]
# Enumerate all relaxed candidate offsets from one observation independently.
candidates=[]
for K in range(c[lo][0]-35,c[lo][0]+1):
    if all(0<=a[0]-K<=35 for a in c.values()):candidates.append(K)
assert candidates==[] and r['outcome']=='EXCLUDED_LITERAL_COMMON_FIRST_CAST'
for K in r['synthetic_offsets']:
    outputs=[K+x for x in [0,35,4,19,2,11,6,29,7]]
    assert max(outputs)-35<=K<=min(outputs)
assert max(r['negative'])-min(r['negative'])>35
assert max(a[0]+7 for a in c.values())-min(a[0]+7 for a in c.values())==53
out=dict(status='PASS',result_sha256=sha(P/'result.json'),audit_code_sha256=sha(Path(__file__)),
         certificate=dict(low_panel=lo,low_position=0,low_value=27,high_panel=hi,high_position=0,high_value=80,
                          actual_difference=53,maximum_input_difference=35),
         scope='Literal direct numeric first-cast output/common reset/budget85/english123; no general wand-family exclusion')
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
