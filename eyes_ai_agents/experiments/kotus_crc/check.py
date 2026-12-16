import collections,hashlib,html,json,re,struct,unicodedata,zlib
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    receipt=json.loads((P/'source_receipt.json').read_text());assert receipt['fetch_sha256']==sha(P/'fetch.py') and receipt['plan_sha256']==sha(P/'PLAN.md');assert len(receipt['attempts'])==2 and receipt['selected']['attempt']==1;assert '403' in receipt['attempts'][0]['error'];entry=receipt['attempts'][1];raw=(P/'source'/entry['file']).read_bytes();assert entry['status']==200 and len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']==receipt['selected']['xml_sha256']==sha(P/'source/words.xml')
    # Independent XML-field scanner; the retained file has simple <s>text</s>
    # records. Exact count and text order are compared via normalization/hash.
    records=[html.unescape(v.decode('utf-8')) for v in re.findall(rb'<s>(.*?)</s>',raw,re.S)];words=sorted({unicodedata.normalize('NFC',w) for w in records});assert len(records)==r['xml_records']==94110 and len(words)==r['distinct_NFC_headwords']==93696 and digest(words)==r['word_order_sha256'];assert 'lumikki' not in words and not r['known_lumikki']['in_wordlist']
    table=bytes(int(f'{b:08b}'[::-1],2) for b in range(256))
    def crc(data):return int(f'{zlib.crc32(data.translate(table)):032b}'[::-1],2)
    assert crc(b'123456789')==0xfc891918 and crc(b'lumikki')==0x7486f6ac;assert r['known_lumikki']['crc_integer_hex']=='7486f6ac' and r['known_lumikki']['comparison_field_hex']=='acf68674';assert int.from_bytes(crc(b'lumikki').to_bytes(4,'big'),'little')==0xacf68674
    vector=b''.join(crc(w.encode('utf-8')).to_bytes(4,'big') for w in words);assert vector==(P/'fields.bin').read_bytes() and hashlib.sha256(vector).hexdigest()==r['field_vector_sha256'];values=struct.unpack('<'+'I'*len(words),vector);lookup=collections.defaultdict(list)
    for word,v in zip(words,values):lookup[v].append(word)
    assert sum(len(v)>1 for v in lookup.values())==r['dictionary_collision_fields']
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036;native=json.loads((ROOT/'experiments/installed_binary/extraction.json').read_text());old=json.loads((ROOT/'experiments/snow_white_crc_cast/result.json').read_text())
    for name,row in rows.items():
        firstrow=[]
        for i,v in enumerate(row[:26]):
            if i%2==0:firstrow.extend(divmod(v//5,5))
            else:firstrow.append(v%5)
        # Closed-form radix powers, not producer's incremental overflow loop.
        candidates=[(k,sum((firstrow[j]+1)*7**(k-j) for j in range(k))) for k in range(1,len(firstrow)+1)];k,word=max((k,v) for k,v in candidates if v<2**64);target=r['targets'][name];assert target=={'high':word>>32,'word_hex':f'{word:016x}','storage_token_interval':[0,k]};lo,hi=next(m for m in native['messages'] if m['name']==name)['pairs'][0];assert word==lo+(hi<<32) and hi==old['targets'][name]['high'];assert r['matches'][name]==lookup.get(hi,[])
    assert not any(r['matches'].values()) and r['new_non_E1_matches']=={}
    for bit,c in enumerate(r['bit_damage_controls']):
        query=0xacf68674^(1<<bit);assert c=={'flipped_bit':bit,'query_hex':f'{query:08x}','matches':lookup.get(query,[])} and 'lumikki' not in c['matches']
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'source_receipt_sha256':sha(P/'source_receipt.json'),'headwords_independently_hashed':len(words),'targets_verified':9,'known_lumikki_present':False,'scope':'Alternate XML scanner, reflected-zlib/input-output bit reversal vs table-directCRC on all headwords, exact vector/preimages, closed-form corpus storage packing/native bindings/hash/control checks. Not original2022replication, intent, key, language or plaintext proof.'};(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
