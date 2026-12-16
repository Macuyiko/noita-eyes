import hashlib,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
result=json.loads((P/'result.json').read_bytes());corpus=json.loads((R/'data/corpus.json').read_bytes());names=corpus['names']
answer=next(x for x in result['actual'] if x['entry']==1 and x['hypotheses']==[1,2,3])['decisions'][1]
assert answer['status']=='PARTIAL_TABLES' and answer['alphabet_upper_bound']==19
mapping=answer['mapping'];table=[[None]*19 for _ in range(83)];plain={};at=0;iv={}
for name in names:
    raw=corpus['full'][name];iv[name]=raw[0];plain[name]=mapping[at+1:at+len(raw)];assert mapping[at]==-1
    for i,char in enumerate(plain[name],1):
        slot=table[raw[i-1]][char];assert slot is None or slot==raw[i];table[raw[i-1]][char]=raw[i]
    at+=len(raw)
fixed=sum(v is not None for row in table for v in row);assert fixed==850
for previous,row in enumerate(table):
    unused=iter(sorted(set(range(83))-set(row)-{previous}))
    for char in range(19):
        if row[char] is None:row[char]=next(unused)
    assert len(set(row))==19 and previous not in row
for name in names:
    raw=[iv[name]]
    for char in plain[name]:raw.append(table[raw[-1]][char])
    assert raw==corpus['full'][name]
output=dict(status='CONSTRUCTED_COMPATIBILITY_ONLY',source_result_sha256=sha((P/'result.json').read_bytes()),corpus_sha256=sha((R/'data/corpus.json').read_bytes()),input_codes=19,table=table,table_sha256=sha(canonical(table)),iv=iv,plaintext_codes=plain,fixed_entries=fixed,completed_entries=83*19-fixed,
    nominal_unrestricted_no_double_table_family_bits=83*(math.lgamma(83)-math.lgamma(64))/math.log(2),nominal_fixed_width_table_bits=83*19*math.log2(83),
    hashes={p.name:sha(p.read_bytes()) for p in [P/'COMPLETION_NOTE.md',P/'complete.py']})
(P/'countermodel.json').write_bytes(canonical(output)+b'\n');print(output['status'],fixed,output['completed_entries'],output['table_sha256'])
