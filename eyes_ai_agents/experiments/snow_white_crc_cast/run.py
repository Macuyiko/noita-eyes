import hashlib,json,random,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
NAMES=['viisas','ujo','nuhanenä','unelias','vilkas','lystikäs','jörö']
def crc(data):
    n=0xffffffff
    for b in data:
        n^=b<<24
        for _ in range(8):n=((n<<1)^(0x04c11db7 if n&0x80000000 else 0))&0xffffffff
    return n^0xffffffff
def field(name):return int.from_bytes(crc(unicodedata.normalize('NFC',name).encode()).to_bytes(4,'big'),'little')
assert crc(b'123456789')==0xfc891918 and crc(b'lumikki')==0x7486f6ac
assert field('lumikki')==0xacf68674
rng=random.Random(290001);controls=[]
for _ in range(2):
    slots=[field(n) for n in NAMES]+[field('fixture')];rng.shuffle(slots)
    matches={n:[i for i,v in enumerate(slots) if v==field(n)] for n in NAMES}
    assert all(len(v)==1 for v in matches.values())
    damaged=slots[:];damaged[matches[NAMES[0]][0]]^=1;assert field(NAMES[0]) not in damaged
    controls.append(dict(fields=slots,matches=matches,damaged=damaged))
raw=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(raw)['full']
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
sourcebytes=(ROOT/'experiments/installed_binary/extraction.json').read_bytes();native=json.loads(sourcebytes)
targets={}
for n,row in rows.items():
    top=[];bottom=[]
    for i,v in enumerate(row[:26]):
        a,b,c=v//25,v//5%5,v%5
        if i%2==0:top.extend((a,b));bottom.append(c)
        else:top.append(c);bottom.extend((b,a))
    tokens=top+[5]+bottom+[5];value=0;used=0
    for t in tokens:
        candidate=7*value+t+1
        if candidate*7>=2**64:break
        value=candidate;used+=1
    word=value*7;lo,hi=next(m for m in native['messages'] if m['name']==n)['pairs'][0]
    assert word==lo+(hi<<32)
    targets[n]=dict(high=hi,word_hex=hex(word),storage_token_interval=[0,used])
records=[]
for name in ['lumikki']+NAMES:
    data=unicodedata.normalize('NFC',name).encode('utf-8');digest=crc(data)
    records.append(dict(name=name,input_hex=data.hex(),input_sha256=sha(data),crc_hex=hex(digest),comparison_field_hex=hex(field(name)),
                        matches=[n for n,t in targets.items() if t['high']==field(name)]))
result=dict(corpus_sha256=sha(raw),native_extraction_sha256=sha(sourcebytes),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),
            names=NAMES,controls=controls,targets=targets,records=records,
            new_matches=sum(len([n for n in r['matches'] if n!='E1']) for r in records[1:]),
            interpretation='Knownlumikki/E1byte relation exposed; new prediction allseven dwarfnames in otherfirstwordhigh fields only. No name-encoding-CRC-endian search or body language/key conclusion.')
(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(new_matches=result['new_matches'],records=records),ensure_ascii=False,indent=2))
