import csv,hashlib,io,json,re,struct,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_text(encoding='utf-8'));game=Path(r['game'])
assert r['corpus_sha256']==sha((R/'data/corpus.json').read_bytes())
assert sum(map(len,json.loads((R/'data/corpus.json').read_text())['full'].values()))==1036
assert r['code_sha256']==sha((P/'run.py').read_bytes()) and r['plan_sha256']==sha((P/'PLAN.md').read_bytes())
markers=['!Fi','!FI','Fi!','FI!','FI358'];tokens=['fi','fi_FI','fi-FI',*markers,'Finnish','Suomi'];ext={'.lua','.xml','.txt','.csv','.json','.frag','.vert','.glsl','.fx'}
assert r['markers']==markers and r['native_tokens']==tokens and set(r['extensions'])==ext
fixture=b'!Fi !FI Fi! FI! FI358'
for token in markers:assert list(re.finditer(re.escape(token.encode()),fixture))
assert not list(re.finditer(rb'(?<=\x00)fi(?=\x00)',b'prefixfi\0'))
assert [m.start() for m in re.finditer(rb'(?<=\x00)fi(?=\x00)',b'\0fi\0')]==[1]
def inspect(name,b):
    hits=[]
    for token in markers:
        for m in re.finditer(re.escape(token.encode()),b):hits.append(dict(kind='marker',token=token,offset=m.start(),context=repr(b[max(0,m.start()-48):m.end()+48])))
    for m in re.finditer(rb'\b(?:fi_FI|fi-FI|Finnish|Suomi)\b',b,re.I):hits.append(dict(kind='locale_word',token=m.group().decode('ascii'),offset=m.start(),context=repr(b[max(0,m.start()-48):m.end()+48])))
    return dict(name=name,bytes=len(b),sha256=sha(b),hits=hits)
b=(game/'data/data.wak').read_bytes();assert sha(b)==r['wak']['sha256'] and len(b)==r['wak']['bytes']
stream=io.BytesIO(b)
def integer():return int.from_bytes(stream.read(4),'little')
assert integer()==0;count=integer();end=integer();assert integer()==0
members=[];names=[]
for _ in range(count):
    offset=integer();size=integer();length=integer();name=stream.read(length).decode('utf-8');names.append(name)
    assert end<=offset<=offset+size<=len(b)
    if Path(name).suffix.lower() in ext:members.append(inspect(name,b[offset:offset+size]))
assert stream.tell()==end and len(set(names))==count==r['wak']['entries']
assert members==r['wak']['selected']
loose=[];paths=sorted(p for p in (game/'data/translations').iterdir() if p.is_file())
for path in paths:
    payload=path.read_bytes();row=inspect(str(path),payload)
    if path.suffix=='.csv':row['first_csv_record']=next(csv.reader(payload.decode('utf-8-sig').splitlines()))
    if path.suffix=='.xml':
        root=ET.fromstring(payload);row['xml']=dict(tag=root.tag,attributes=root.attrib,children=[dict(tag=e.tag,attributes=e.attrib,text=e.text) for e in root])
    loose.append(row)
assert loose==r['loose'] and any(Path(x['name']).name=='en.xml' for x in loose)
assert all('en' in x['first_csv_record'] for x in loose if 'first_csv_record' in x)
for native in r['native']:
    payload=(game/native['name']).read_bytes();assert sha(payload)==native['sha256'] and len(payload)==native['bytes']
    for token in tokens:
        matches=[m.start() for m in re.finditer(rb'(?<=\x00)'+re.escape(token.encode())+rb'(?=\x00)',payload)]
        assert matches==native['tokens'][token]
    for token,locations in native['controls'].items():assert [m.start() for m in re.finditer(re.escape(token.encode()),payload)]==locations and locations
context=json.loads((P/'fi_hit_context.json').read_text());payload=(game/'noita.exe').read_bytes();offset=context['offset']
assert offset==r['native'][0]['tokens']['fi'][0] and payload[offset-1:offset+3]==b'\0fi\0'
pe=int.from_bytes(payload[60:64],'little');count=int.from_bytes(payload[pe+6:pe+8],'little');optional=int.from_bytes(payload[pe+20:pe+22],'little');table=pe+24+optional
sections=[];imagebase=int.from_bytes(payload[pe+24+28:pe+24+32],'little')
allsections=[]
for i in range(count):
    at=table+40*i;name=payload[at:at+8].rstrip(b'\0').decode();vs,va,rs,ro=struct.unpack_from('<4I',payload,at+8);flags=int.from_bytes(payload[at+36:at+40],'little');allsections.append((name,va,vs,rs,ro,flags))
    if ro<=offset<ro+rs:sections.append(dict(name=name,flags=hex(flags),offset_in_section=offset-ro,virtual_address=hex(imagebase+va+offset-ro)))
assert sections==context['sections'] and payload[offset-16:offset+18].hex()==context['context_hex']
words=[dict(offset=offset-1+4*i,value=int.from_bytes(payload[offset-1+4*i:offset+3+4*i],'little')) for i in range(-6,3)]
assert words==context['aligned_words'] and offset-1==context['aligned_word_start']
assert context['differences']==[words[i+1]['value']-words[i]['value'] for i in range(8)]==[18]*8
assert all(any(name=='.text' and imagebase+va<=w['value']<imagebase+va+max(vs,rs) for name,va,vs,rs,ro,flags in allsections) for w in words)
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),context_sha256=sha((P/'fi_hit_context.json').read_bytes()),dependencies={'run.py':r['code_sha256'],'PLAN.md':r['plan_sha256'],'corpus':r['corpus_sha256']},wak_text_members=len(members),loose_files=len(loose),marker_hits=sum(len(x['hits']) for x in members+loose),native_fi_scope='Aligned pointer-sized numeric words in executable section, not an established locale string')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
