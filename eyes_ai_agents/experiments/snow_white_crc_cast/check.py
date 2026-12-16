import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)==r['corpus_sha256']
assert sum(map(len,rows.values()))==1036
source=(ROOT/'experiments/installed_binary/extraction.json').read_bytes();assert sha(source)==r['native_extraction_sha256']
assert sha((P/'run.py').read_bytes())==r['code_sha256'] and sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
assert r['names']==['viisas','ujo','nuhanenä','unelias','vilkas','lystikäs','jörö']
def crc(data):
    number=(0xffffffff<<(8*len(data)))^(int.from_bytes(data,'big')<<32)
    while number.bit_length()>32:number^=((1<<32)|0x04c11db7)<<(number.bit_length()-33)
    return number^0xffffffff
assert crc(b'123456789')==0xfc891918
for n,row in rows.items():
    top=[]
    for column in range(39):
        k,rem=divmod(column,3);index=2*k+(rem==2);divisor=[25,5,1][rem]
        top.append(row[index]//divisor%5)
    candidates=[(length,int(''.join(str(v+1) for v in top[:length])+'0',7)) for length in range(1,40)]
    length,word=max((p for p in candidates if p[1]<2**64),key=lambda p:p[0])
    assert r['targets'][n]==dict(high=word>>32,word_hex=hex(word),storage_token_interval=[0,length])
    lo,hi=next(m for m in json.loads(source)['messages'] if m['name']==n)['pairs'][0]
    assert word==lo+(hi<<32)
for rec in r['records']:
    data=rec['name'].encode('utf-8');assert data.hex()==rec['input_hex'] and sha(data)==rec['input_sha256']
    number=crc(data);assert hex(number)==rec['crc_hex']
    field=int.from_bytes(number.to_bytes(4,'big'),'little');assert hex(field)==rec['comparison_field_hex']
    assert rec['matches']==[n for n,t in r['targets'].items() if t['high']==field]
assert r['records'][0]['matches']==['E1']
assert not any(rec['matches'] for rec in r['records'][1:]) and r['new_matches']==0
for fixture in r['controls']:
    for rec in r['records'][1:]:
        field=int(rec['comparison_field_hex'],16)
        assert fixture['matches'][rec['name']]==[i for i,v in enumerate(fixture['fields']) if v==field]
        assert len(fixture['matches'][rec['name']])==1
    assert int(r['records'][1]['comparison_field_hex'],16) not in fixture['damaged']
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             verified='Independent GF2longdivisionCRC and closedformtopglyph/power-sumfirstword; all names/input hashes/target matches/source-word bindings; two shuffled positive field fixtures/damage. No targetplaintext or originaldatabase significance.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
