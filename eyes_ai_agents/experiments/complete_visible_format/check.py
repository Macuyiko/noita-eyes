"""Native byte binding, power-sum base7 reading and independent triangle indexing."""
import hashlib,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
corpusbytes=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(corpusbytes)['full']
sourcebytes=(ROOT/'experiments/installed_binary/extraction.json').read_bytes();source=json.loads(sourcebytes)
assert sha(corpusbytes)==r['corpus_sha256'] and sha(sourcebytes)==r['source_sha256']
assert sha((ROOT/'data/raw/messages.txt').read_bytes())==r['original_sha256']
assert sha((P/'run.py').read_bytes())==r['code_sha256']
assert sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
exe=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe').read_bytes()
assert sha(exe)==source['local_executable_sha256']
u16=lambda o:struct.unpack_from('<H',exe,o)[0]
u32=lambda o:struct.unpack_from('<I',exe,o)[0]
pe=u32(0x3c);assert exe[pe:pe+4]==b'PE\0\0';optional=pe+24
assert u16(optional)==0x10b;imagebase=u32(optional+28);sections=optional+u16(pe+20)
def file_offset(va):
    rva=va-imagebase
    for i in range(u16(pe+6)):
        s=sections+40*i;start=u32(s+12);size=u32(s+16);offset=u32(s+20)
        if start<=rva<start+size:return offset+rva-start
    raise AssertionError('Unmapped store')
storecount=0
for message in source['messages']:
    vals=[]
    for s in message['stores']:
        b=bytes.fromhex(s['bytes']);off=file_offset(s['va'])
        assert exe[off:off+len(b)]==b and int.from_bytes(b[-4:],'little')==s['value']
        vals.append(s['value']);storecount+=1
    assert vals==[v for pair in message['pairs'] for v in pair]
assert storecount==300

def read_words(words):
    tokens=[]
    for w in words:
        assert 0<w<2**64 and w%7==0
        p=1
        while p*7<=w:p*=7
        digits=[]
        while p:
            digit=w//p;w-=digit*p;digits.append(digit);p//=7
        assert digits[-1]==0 and all(1<=x<=6 for x in digits[:-1])
        tokens.extend(d-1 for d in digits[:-1])
    return tokens

def read_triangles(tokens):
    rows=[];current=[]
    for t in tokens:
        if t==5:assert current;rows.append(current);current=[]
        else:assert 0<=t<=4;current.append(t)
    assert not current and len(rows)%2==0
    values=[]
    for a in range(0,len(rows),2):
        top,bottom=rows[a:a+2];size=(len(top)+len(bottom))//3
        assert len(top)+len(bottom)==3*size
        for j in range(size):
            k=3*(j//2)
            x,y,z=(top[k],top[k+1],bottom[k]) if j%2==0 else (bottom[k+2],bottom[k+1],top[k+2])
            values.append(25*x+5*y+z)
    return values,rows

assert len(r['fixtures'])==89
for f in r['fixtures']:assert read_triangles(read_words(f['words']))[0]==f['values']
for record,message in zip(r['records'],source['messages']):
    assert record['name']==message['name'];name=record['name']
    assert record['words']==[lo+(hi<<32) for lo,hi in message['pairs']]
    tokens=read_words(record['words']);assert tokens==record['tokens']
    values,rows=read_triangles(tokens);assert values==corpus[name]
    assert list(map(len,rows))==record['row_lengths']
    lengths=[]
    for start in range(0,len(values),26):
        remaining=min(26,len(values)-start);lengths.extend(((3*remaining+1)//2,3*remaining//2))
    assert lengths==record['row_lengths']
    # Every word boundary is forced by maximal unsigned64 accumulation.
    consumed=0
    for i,w in enumerate(record['words']):
        part=read_words([w]);consumed+=len(part)
        if i+1<len(record['words']):assert ((w//7)*7+tokens[consumed]+1)*7>2**64-1
assert r['total_words']==150 and r['total_storage_tokens']==3194
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             native_sha256=sha(exe),verified='All300logical store immediates in current PE mapped source bytes; all150words and3194tokens; independent power-sum inverse/triangle indexing; deterministic row lengths; greedy boundaries;89fixture inverse checks. No native execution or original-build authentication.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
