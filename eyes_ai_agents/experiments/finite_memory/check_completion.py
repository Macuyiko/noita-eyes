import hashlib,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
out=json.loads((P/'countermodel.json').read_bytes());result=json.loads((P/'result.json').read_bytes());corpus=json.loads((R/'data/corpus.json').read_bytes())
assert out['status']=='CONSTRUCTED_COMPATIBILITY_ONLY' and out['source_result_sha256']==sha((P/'result.json').read_bytes()) and out['corpus_sha256']==sha((R/'data/corpus.json').read_bytes())
for name,digest in out['hashes'].items():assert sha((P/name).read_bytes())==digest
table=out['table'];assert len(table)==83 and out['input_codes']==19 and sha(canonical(table))==out['table_sha256'];observed={};at=0
mapping=next(x for x in result['actual'] if x['entry']==1 and x['hypotheses']==[1,2,3])['decisions'][1]['mapping']
for name in corpus['names']:
    raw=corpus['full'][name];plain=out['plaintext_codes'][name];assert out['iv'][name]==raw[0] and plain==mapping[at+1:at+len(raw)] and mapping[at]==-1
    for i,char in enumerate(plain,1):
        assert table[raw[i-1]][char]==raw[i] and table[raw[i-1]].index(raw[i])==char
        observed[raw[i-1],char]=raw[i]
    at+=len(raw)
assert at==1036 and len(observed)==out['fixed_entries']==850 and out['completed_entries']==727
for previous,row in enumerate(table):
    assert len(row)==len(set(row))==19 and all(0<=v<83 and v!=previous for v in row)
    legal=[v for v in range(83) if v!=previous and v not in [c for (p,_),c in observed.items() if p==previous]]
    missing=[char for char in range(19) if (previous,char) not in observed]
    assert [row[char] for char in missing]==legal[:len(missing)]
for a,s,b,t,length in [('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]:
    # body code index is raw index minus one; exclude each observed entry cell.
    assert out['plaintext_codes'][a][s:s+length-1]==out['plaintext_codes'][b][t:t+length-1]
assert abs(out['nominal_fixed_width_table_bits']-83*19*math.log2(83))<1e-8
assert abs(out['nominal_unrestricted_no_double_table_family_bits']-83*sum(math.log2(v) for v in range(64,83)))<1e-8
receipt=dict(status='PASS',full_raw_cells=1036,decoded_body_cells=1027,complete_context_code_entries=1577,observed_entries=850,deterministic_completion_entries=727,hypothesis_equalities=96,table_sha256=out['table_sha256'],countermodel_sha256=sha((P/'countermodel.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
(P/'check_completion.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))
