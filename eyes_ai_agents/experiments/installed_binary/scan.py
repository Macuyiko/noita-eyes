"""Own PE header/range reader plus frozen literal storage signatures."""
import hashlib,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];INSTALL=Path('D:/SteamLibrary/steamapps/common/Noita')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sections(data):
    assert data[:2]==b'MZ';pe=struct.unpack_from('<I',data,60)[0];assert data[pe:pe+4]==b'PE\0\0'
    machine,count,stamp,_,_,optional,_=struct.unpack_from('<HHIIIHH',data,pe+4);opt=pe+24;magic=struct.unpack_from('<H',data,opt)[0]
    assert magic in [0x10b,0x20b];base=struct.unpack_from('<I' if magic==0x10b else '<Q',data,opt+(28 if magic==0x10b else 24))[0];table=opt+optional;out=[]
    for i in range(count):
        at=table+40*i;name=data[at:at+8].rstrip(b'\0').decode('ascii');virtualsize,rva,rawsize,offset=struct.unpack_from('<4I',data,at+8);flags=struct.unpack_from('<I',data,at+36)[0]
        assert offset+rawsize<=len(data);out.append(dict(name=name,virtual_size=virtualsize,rva=rva,raw_size=rawsize,file_offset=offset,flags=flags))
    return dict(machine=machine,optional_magic=magic,image_base=base,coff_timestamp=stamp,sections=out)
def findall(data,needle):
    at=0;out=[]
    while True:
        at=data.find(needle,at)
        if at<0:return out
        out.append(at);at+=1
source=ROOT/'experiments/input_provenance/resources/xkeeper.php';pairs=[(int(a,16),int(b,16)) for a,b in re.findall(r'\[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]',source.read_text())];assert len(pairs)==150
reports=[]
for filename in ['noita.exe','noita_dev.exe']:
    path=INSTALL/filename;data=path.read_bytes();pe=sections(data);matches=[]
    for word,(lo,hi) in enumerate(pairs):
        low=struct.pack('<I',lo);high=struct.pack('<I',hi);raw=findall(data,low+high);text=findall(data,f'0x{lo:x}'.encode());near=[]
        for at in findall(data,low):
            for other in findall(data[max(0,at-32):at+36],high):
                where=max(0,at-32)+other
                if where!=at and abs(where-at)<=32:near.append([at,where])
        matches.append(dict(word=word,low=lo,high=hi,raw_pair_offsets=raw,low_hex_offsets=text,nearby_immediate_offsets=near))
    reports.append(dict(filename=filename,path=str(path),bytes=len(data),sha256=sha(path),pe=pe,matches=matches))
    print(filename,'bytes',len(data),'machine',pe['machine'],'pair words',sum(bool(m['raw_pair_offsets']) for m in matches),'near words',sum(bool(m['nearby_immediate_offsets']) for m in matches),flush=True)
    for m in matches[:3]:print(json.dumps(m),flush=True)
result=dict(protocol_sha256=sha(HERE/'PROTOCOL.md'),source_sha256=sha(source),code_sha256=sha(HERE/'scan.py'),reports=reports,meaning='Static literal candidate locations only; values not independently extracted/reconstructed yet.')
(HERE/'scan.json').write_text(json.dumps(result,indent=2)+'\n')
