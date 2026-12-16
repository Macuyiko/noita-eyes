"""Post-fit exact inactive-card migration witness, not a candidate search."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def decode(deck,k,rows):
    output=[]
    for row in rows:
        d=list(deck);slots=[]
        for c in row:p=d.index(c);slots.append(p);d.pop(p);d.insert(k,c)
        output.append(slots)
    return output

report=json.loads((OUT/'report.json').read_text());records=[]
for case in report['cases']:
    p=ROOT/'experiments/bank_inference/results'/case['case']/'source.json';source=json.loads(p.read_text());key=source['key'];d=key['deck'];k=key['depth'];S=key['active'];lo,hi=case['span']
    assert lo>0 or hi<83
    if hi<83:newdeck=[d[-1]]+d[:-1];delta=1;moved=d[-1]
    else:newdeck=d[1:]+[d[0]];delta=-1;moved=d[0]
    alternate=dict(deck=newdeck,depth=k+delta,active=[p+delta for p in S]);slots=decode(newdeck,k+delta,source['rows'])
    assert newdeck[k+delta]==d[k] and sorted(newdeck)==list(range(83)) and 0<=min(alternate['active'])<=max(alternate['active'])<83
    assert slots==[[p+delta for p in row] for row in source['slots']] and all(p in alternate['active'] for row in slots for p in row)
    trueleft=set(d[:k]);other=set(range(83))-{d[k]}-trueleft
    assert set(newdeck[:k+delta]) not in [trueleft,other]
    records.append(dict(case=case['case'],source_sha256=sha(p),original_key_sha256=source['key_sha256'],delta=delta,moved_unreachable_card=moved,
                        alternate_key=alternate,alternate_key_sha256=hashlib.sha256(json.dumps(alternate,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                        full_shifted_slots=slots,all1036_supported=True,banks_differ_mod_reflection=True))
result=dict(scope='Post-fit exact inactive-end migration certificate from N92band theorem; no fit/model change or success rewrite.',records=records,
    report_sha256=sha(OUT/'report.json'),script_sha256=sha(__file__),plant_seed_caveat='Unknown-key ambiguity, not conditional on private fixed plant generation seed which selects the original.')
with (OUT/'ambiguity.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print('8fullraw/slottranslated different-bank witnesses, not new key recovery.')
