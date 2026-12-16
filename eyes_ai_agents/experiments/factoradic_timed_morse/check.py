import hashlib,itertools,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)==r['corpus_sha256']
assert sum(map(len,rows.values()))==1036
for filename,field in [('run.py','code_sha256'),('PLAN.md','plan_sha256')]:assert sha((P/filename).read_bytes())==r[field]
catalogbytes=(ROOT/'experiments/morse_roles/codes.json').read_bytes();assert sha(catalogbytes)==r['catalog_sha256']
assert sha((ROOT/'experiments/morse_roles/itu.txt').read_bytes())==r['timing_source_sha256']
catalog=json.loads(catalogbytes);allowed={v:k for k,v in catalog.items()}
perms=list(itertools.permutations(range(6)));table=[p.index(5)-2 for p in perms[:83]]
assert table==r['readout'] and set(table)==set(range(4))
def decode(row,h,key):
    text=''.join('.-|/'[key[table[v]]] for v in row[h:]);matches=list(re.finditer('[.-]+',text))
    for match in matches:
        if match.group() not in allowed:return dict(valid=False,reason='UNLISTED_CODE',signal=match.group(),span=[h+match.start(),h+match.end()])
    out=[];prior=0
    for match in matches:
        if out and '/' in text[prior:match.start()]:out.append(' ')
        out.append(allowed[match.group()]);prior=match.end()
    return dict(valid=True,text=''.join(out))
assert len(r['controls'])==24
for c in r['controls']:
    assert sha(dump(c['key']))==c['key_sha256'] and sha(dump(c['rows']))==c['input_sha256']
    assert decode(c['rows'],0,c['key'])==dict(valid=True,text='THE EYES 83')
assert [(c['h'],tuple(c['key'])) for c in r['configurations']]==list(itertools.product((0,1),itertools.permutations(range(4))))
for c in r['configurations']:
    for n,row in rows.items():assert decode(row,c['h'],c['key'])==c['panels'][n]
survivors=sum(all(p['valid'] for p in c['panels'].values()) for c in r['configurations'])
assert survivors==r['global_survivors']==0
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             initial_code_sha256=sha((P/'run_initial.py').read_bytes()),initial_plan_sha256=sha((P/'PLAN.initial.md').read_bytes()),
             verified='Independent lexicographic list lookup and regex tokens/all432panelstatuses-firstinvalidspans/fullvalidtexts,24suppliedrole controls and hashes. Initialfive-class premise false; amendedfour-class model fixed before target run.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
