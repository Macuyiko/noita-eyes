import csv,hashlib,io,json,re,struct,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent;GAME=Path('D:/SteamLibrary/steamapps/common/Noita')
sha=lambda b:hashlib.sha256(b).hexdigest()
MARKERS=['!Fi','!FI','Fi!','FI!','FI358'];NATIVE=['fi','fi_FI','fi-FI',*MARKERS,'Finnish','Suomi']
CONTROLS=['SecretsOfTheAllSeeing','ThreeEyesAreWatchingYou']
EXT={'.lua','.xml','.txt','.csv','.json','.frag','.vert','.glsl','.fx'}
pattern=re.compile(rb'\b(?:fi_FI|fi-FI|Finnish|Suomi)\b',re.I)
def findall(b,needle):
    out=[];pos=b.find(needle)
    while pos>=0:out.append(pos);pos=b.find(needle,pos+1)
    return out
def inspect(name,b):
    hits=[]
    for token in MARKERS:
        for offset in findall(b,token.encode()):hits.append(dict(kind='marker',token=token,offset=offset,context=repr(b[max(0,offset-48):offset+len(token)+48])))
    for m in pattern.finditer(b):hits.append(dict(kind='locale_word',token=m.group().decode('ascii'),offset=m.start(),context=repr(b[max(0,m.start()-48):m.end()+48])))
    return dict(name=name,bytes=len(b),sha256=sha(b),hits=hits)
def main():
    assert findall(b'!Fi !FI Fi! FI! FI358',b'!Fi')==[0]
    assert findall(b'prefixfi\0',b'\0fi\0')==[] and findall(b'\0fi\0',b'\0fi\0')==[0]
    cp=R/'data/corpus.json';corpus=cp.read_bytes();assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,json.loads(corpus)['full'].values()))==1036
    path=GAME/'data/data.wak';b=path.read_bytes();assert len(b)<=64*1024**2 and sha(b)=='c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3'
    zero,count,end,reserved=struct.unpack_from('<4I',b);assert zero==reserved==0
    pos=16;entries=[]
    for _ in range(count):
        offset,size,n=struct.unpack_from('<3I',b,pos);pos+=12;name=b[pos:pos+n].decode('utf-8');pos+=n
        assert offset>=end and offset+size<=len(b);entries.append((name,offset,size))
    assert pos==end and count==len({n for n,_,_ in entries})==14745
    members=[inspect(n,b[o:o+s]) for n,o,s in entries if Path(n).suffix.lower() in EXT]
    locale=GAME/'data/translations';files=sorted(p for p in locale.iterdir() if p.is_file());assert sum(p.stat().st_size for p in files)<=8*1024**2
    loose=[]
    for path in files:
        payload=path.read_bytes();record=inspect(str(path),payload)
        if path.suffix=='.csv':record['first_csv_record']=next(csv.reader(io.StringIO(payload.decode('utf-8-sig'))))
        if path.suffix=='.xml':
            root=ET.fromstring(payload);record['xml']=dict(tag=root.tag,attributes=root.attrib,children=[dict(tag=e.tag,attributes=e.attrib,text=e.text) for e in root])
        loose.append(record)
    native=[]
    hashes={'noita.exe':'808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd','noita_dev.exe':'d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285'}
    for name,h in hashes.items():
        payload=(GAME/name).read_bytes();assert len(payload)<=256*1024**2 and sha(payload)==h
        native.append(dict(name=name,bytes=len(payload),sha256=h,tokens={t:[i+1 for i in findall(payload,b'\0'+t.encode()+b'\0')] for t in NATIVE},controls={t:findall(payload,t.encode()) for t in CONTROLS}))
    assert all(all(row['controls'][t] for t in CONTROLS) for row in native)
    assert any(Path(row['name']).name=='en.xml' for row in loose)
    result=dict(corpus_sha256=sha(corpus),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),game=str(GAME),wak=dict(bytes=len(b),sha256=sha(b),entries=count,selected=members),loose=loose,native=native,markers=MARKERS,native_tokens=NATIVE,extensions=sorted(EXT))
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(selected_wak=len(members),wak_hits=[x for x in members if x['hits']],loose_hits=[x for x in loose if x['hits']],csv_headers={Path(x['name']).name:x.get('first_csv_record') for x in loose if 'first_csv_record' in x},native=native),ensure_ascii=False))
if __name__=='__main__':main()
