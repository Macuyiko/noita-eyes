import hashlib,json,struct
from pathlib import Path
from static import candidates,references
HERE=Path(__file__).resolve().parent
m=dict(image_base=0x400000,sections=[dict(name='.text',rva=0x1000,file_offset=0x100,size=0x200,flags=0x60000020),dict(name='.rdata',rva=0x2000,file_offset=0x400,size=0x200,flags=0x40000040)])
data=bytearray(0x600);name=0x402050;fn=0x401030;data[0x120:0x12a]=b'\x68'+struct.pack('<I',fn)+b'\x68'+struct.pack('<I',name);data[0x420:0x428]=struct.pack('<II',name,fn)
refs=references(data,m,name);assert [r['file_offset'] for r in refs]==[0x126,0x420]
for r in refs:assert candidates(data,m,r)[0]['target_va']==fn
bad=bytearray(data);bad[0x126]^=1;assert [r['file_offset'] for r in references(bad,m,name)]==[0x420]
r=dict(status='PASS_POINTER_FIXTURES',synthetic_name_references=2,associations_recovered=2,changed_name_pointer_negative=1,code={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['PROTOCOL.md','static.py','preflight.py']})
(HERE/'preflight.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
