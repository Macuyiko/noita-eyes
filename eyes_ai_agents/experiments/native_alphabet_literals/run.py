import hashlib,json,re,struct
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent;GAME=Path('D:/SteamLibrary/steamapps/common/Noita')
sha=lambda b:hashlib.sha256(b).hexdigest()
def candidates(b):
    return [dict(offset=m.start(),text=m.group().decode('ascii'),length=len(m.group())) for m in re.finditer(rb'(?<=\x00)[\x20-\x7e]{26,95}(?=\x00)',b) if len(set(m.group()))==len(m.group())]
def sections(b):
    pe=struct.unpack_from('<I',b,60)[0];assert b[pe:pe+4]==b'PE\0\0';n=struct.unpack_from('<H',b,pe+6)[0];size=struct.unpack_from('<H',b,pe+20)[0];base=pe+24+size;out=[]
    for i in range(n):
        p=base+40*i;name=b[p:p+8].rstrip(b'\0').decode();vs,va,rs,ro=struct.unpack_from('<4I',b,p+8);flags=struct.unpack_from('<I',b,p+36)[0]
        out.append(dict(name=name,raw_start=ro,raw_size=rs,virtual_address=va,virtual_size=vs,flags=flags))
    return out
def main():
    for alphabet in [b'ABCDEFGHIJKLMNOPQRSTUVWXYZ',bytes(range(32,115))]:
        assert candidates(b'\0'+alphabet+b'\0')==[dict(offset=1,text=alphabet.decode(),length=len(alphabet))]
        assert not candidates(b'zz'+alphabet+b'\0')
    assert candidates(b'\0'+b'A'*40+b'\0')==[]
    cp=R/'data/corpus.json';data=cp.read_bytes();assert sha(data)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,json.loads(data)['full'].values()))==1036
    hashes={'noita.exe':'808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd','noita_dev.exe':'d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285'};records=[]
    for name,h in hashes.items():
        path=GAME/name;b=path.read_bytes();assert len(b)<=256*1024**2 and sha(b)==h;s=sections(b);rows=candidates(b)
        for row in rows:
            offset=row['offset'];row['sections']=[x['name'] for x in s if x['raw_start']<=offset< x['raw_start']+x['raw_size']];row['context_hex']=b[max(0,offset-16):offset+row['length']+17].hex()
        records.append(dict(path=str(path),sha256=h,bytes=len(b),sections=s,candidates=rows,exact83=[x for x in rows if x['length']==83]))
    result=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),records=records)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([dict(path=x['path'],candidates=[{k:v for k,v in row.items() if k!='context_hex'} for row in x['candidates']],exact83=len(x['exact83'])) for x in records]))
if __name__=='__main__':main()
