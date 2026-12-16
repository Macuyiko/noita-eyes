import json,struct,hashlib
from pathlib import Path
src=Path('experiments/seed_assets.json')
r=json.loads(src.read_bytes());result=[]
for file,off,k,_ in r['hits']:
 if file.startswith('.git'):continue
 b=(Path(r['root'])/file).read_bytes()
 p=b.rfind(b'FSB5',0,off)
 v,n,h,t,d,codec=struct.unpack_from('<6I',b,p+4)
 assert v==1 and codec==15 and p+60+h+t+d==len(b)
 base=p+60+h+t;cursor=p+60
 for i in range(n):
  info=struct.unpack_from('<Q',b,cursor)[0];cursor+=8
  start=base+((info>>7)&0x7ffffff)*32
  if start>off:break
  packet=start;sample=i
  while info&1:
   info=struct.unpack_from('<I',b,cursor)[0];cursor+=4+((info>>1)&0xffffff)
 while packet<=off:
  size=struct.unpack_from('<H',b,packet)[0];assert size
  if packet+2+size>off:break
  packet+=size+2
 print(file,off,sample,packet,size,packet+2<=off<off+4<=packet+2+size)
 assert packet+2<=off<off+4<=packet+2+size
 digest=hashlib.sha256(b).hexdigest()
 assert digest in str(r['hits'][:4])
 result.append(dict(file=file,sha256=digest,offset=off,key=k,FSB5=p,data=base,sample=sample,packet_header=packet,packet_bytes=size))
Path('experiments/seed_packets.json').write_text(json.dumps(result,indent=2))
