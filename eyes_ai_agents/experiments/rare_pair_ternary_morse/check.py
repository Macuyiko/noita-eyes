"""Independent direct-power expansion and regex token audit; no producer import."""
import hashlib,itertools,json,re
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes())
for field,path in [('corpus_sha256',ROOT/'data/corpus.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md'),('catalog_sha256',ROOT/'experiments/morse_roles/codes.json')]:
    assert r[field]==sha(path.read_bytes())
catalog=json.loads((ROOT/'experiments/morse_roles/codes.json').read_bytes())
labels={v:k for k,v in catalog.items()}
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(rows)==9 and sum(map(len,rows.values()))==1036
def audit(row,h,key):
    chars=[]; owners=[]
    for t in range(h,len(row)):
        v=row[t]
        if v in (0,27):chars.append('/');owners.append(t)
        else:
            q=v-1-int(v>27)
            ds=(q//27,q//9%3,q//3%3,q%3)
            for d in ds:chars.append('.-|'[key[d]]);owners.append(t)
    text=''.join(chars); out=[]; end=None
    for m in re.finditer(r'[.-]+',text):
        token=m.group()
        if token not in labels:
            return dict(valid=False,signal=token,event_span=[m.start(),m.end()],raw_span=[owners[m.start()],owners[m.end()-1]+1])
        if end is not None:
            gap=text[end:m.start()]
            if '/' in gap or len(gap)>=2:out.append(' ')
        out.append(labels[token]);end=m.end()
    return dict(valid=True,text=''.join(out))
for v in set(range(83))-{0,27}:
    q=v-1-int(v>27)
    ds=(q//27,q//9%3,q//3%3,q%3)
    assert sum(d*3**(3-i) for i,d in enumerate(ds))==q
    assert q+1+int(q>=26)==v
expected={(h,key) for h in (0,1) for key in itertools.permutations(range(3))}
assert {(c['h'],tuple(c['key'])) for c in r['controls']}==expected
assert len(r['controls'])==12
for c in r['controls']:
    assert c['key_sha256']==sha(dump(c['key'])) and c['input_sha256']==sha(dump(c['rows']))
    assert audit(c['rows'],c['h'],c['key'])==dict(valid=True,text='THE EYES 83')
    # Build a separate nine-dot negative as four-trit integer packets.
    digits=[c['key'].index(0)]*9+[c['key'].index(2)]*3
    bad=[]
    for i in range(0,12,4):
        q=sum(d*3**(3-j) for j,d in enumerate(digits[i:i+4]))
        bad.append(q+1+int(q>=26))
    assert not audit(bad,0,c['key'])['valid']
assert len(r['configurations'])==12
assert {(c['h'],tuple(c['key'])) for c in r['configurations']}==expected
valid=0; global_survivors=0
for c in r['configurations']:
    assert set(c['panels'])==set(rows)
    for name,row in rows.items():
        got=audit(row,c['h'],c['key'])
        assert got==c['panels'][name],(c['h'],c['key'],name,got,c['panels'][name])
        valid+=got['valid']
    global_survivors+=all(p['valid'] for p in c['panels'].values())
assert global_survivors==r['global_survivors']
receipt=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),panel_checks=108,valid_panel_checks=valid,global_survivors=global_survivors,positive_controls=12,negative_controls=12,payload_roundtrips=81)
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
