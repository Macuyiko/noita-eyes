import collections,hashlib,json,struct,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
TABLE=[]
for b in range(256):
    x=b<<24
    for _ in range(8):x=((x<<1)^(0x04c11db7 if x&0x80000000 else 0))&0xffffffff
    TABLE.append(x)
def crc(data):
    x=0xffffffff
    for b in data:x=((x<<8)&0xffffffff)^TABLE[(x>>24)^b]
    return x^0xffffffff
def field(data):return int.from_bytes(crc(data).to_bytes(4,'big'),'little')
def target(row):
    top=[];bottom=[]
    for i,v in enumerate(row[:26]):
        a,b,c=v//25,v//5%5,v%5
        if i%2==0:top.extend([a,b]);bottom.append(c)
        else:top.append(c);bottom.extend([b,a])
    value=0;used=0
    for t in top+[5]+bottom+[5]:
        candidate=value*7+t+1
        if candidate*7>=2**64:break
        value=candidate;used+=1
    packed=value*7;return {'high':packed>>32,'word_hex':f'{packed:016x}','storage_token_interval':[0,used]}
def main():
    receipt=json.loads((P/'source_receipt.json').read_text());assert receipt['selected'] is not None and receipt['plan_sha256']==sha(P/'PLAN.md');xml=P/'source/words.xml';assert sha(xml)==receipt['selected']['xml_sha256'];assert crc(b'123456789')==0xfc891918 and crc(b'lumikki')==0x7486f6ac and field(b'lumikki')==0xacf68674
    records=[node.text for node in ET.fromstring(xml.read_bytes()).iter('s')];assert records and all(isinstance(w,str) and w for w in records);words=sorted({unicodedata.normalize('NFC',w) for w in records})
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036;targets={name:target(row) for name,row in rows.items()};native=json.loads((ROOT/'experiments/installed_binary/extraction.json').read_text());old=json.loads((ROOT/'experiments/snow_white_crc_cast/result.json').read_text())
    for name,t in targets.items():
        lo,hi=next(m for m in native['messages'] if m['name']==name)['pairs'][0];assert t['high']==hi==old['targets'][name]['high'] and int(t['word_hex'],16)==lo+(hi<<32)
    lookup=collections.defaultdict(list);values=[]
    for word in words:
        v=field(word.encode('utf-8'));values.append(v);lookup[v].append(word)
    matches={name:lookup.get(t['high'],[]) for name,t in targets.items()};controls=[]
    for bit in range(32):
        query=field(b'lumikki')^(1<<bit);found=lookup.get(query,[]);assert 'lumikki' not in found;controls.append({'flipped_bit':bit,'query_hex':f'{query:08x}','matches':found})
    vector=b''.join(struct.pack('<I',v) for v in values);assert not(P/'fields.bin').exists();(P/'fields.bin').write_bytes(vector)
    deps=[ROOT/'data/corpus.json',ROOT/'experiments/installed_binary/extraction.json',ROOT/'experiments/snow_white_crc_cast/result.json',P/'PLAN.md',P/'source_receipt.json',P/'fetch.py',xml,Path(__file__)]
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'xml_records':len(records),'distinct_NFC_headwords':len(words),'word_order_sha256':digest(words),'field_vector_sha256':sha(P/'fields.bin'),'crc_model':'CRC-32/BZIP2, NFC UTF8 exact-case, conventional digest BE bytes compared with native highfield LE bytes','known_lumikki':{'crc_integer_hex':'7486f6ac','comparison_field_hex':'acf68674','in_wordlist':'lumikki' in words},'targets':targets,'matches':matches,'new_non_E1_matches':{name:v for name,v in matches.items() if name!='E1' and v},'dictionary_collision_fields':sum(len(v)>1 for v in lookup.values()),'bit_damage_controls':controls,'terminal':True}
    (P/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:r[k] for k in ['xml_records','distinct_NFC_headwords','known_lumikki','matches','new_non_E1_matches','dictionary_collision_fields']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
