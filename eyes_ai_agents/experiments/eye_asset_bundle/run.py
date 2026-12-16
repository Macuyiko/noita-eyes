import hashlib,json,struct,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];source=Path('D:/SteamLibrary/steamapps/common/Noita/data/data.wak');b=source.read_bytes();sha=lambda x:hashlib.sha256(x).hexdigest();assert sha(b)=='c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3';zero,count,end,reserved=struct.unpack_from('<4I',b);assert zero==reserved==0 and count==14745
entries={};pos=16
for _ in range(count):
    off,size,n=struct.unpack_from('<3I',b,pos);pos+=12;name=b[pos:pos+n].decode('utf8');pos+=n;assert name not in entries and end<=off<=off+size<=len(b);entries[name]=(off,size)
assert pos==end
anchor='data/particles/eye.xml';copied=[];skipped=[]
def payload(name):
    off,size=entries[name];return b[off:off+size]
def copy(name,role):
    if name not in entries:skipped.append({'name':name,'role':role,'status':'UNKNOWN_MISSING'});return
    off,size=entries[name]
    if size>1048576:skipped.append({'name':name,'role':role,'status':'UNKNOWN_SIZE_CAP'});return
    target=P/'assets'/name;assert target.resolve().is_relative_to((P/'assets').resolve());target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload(name));copied.append({'name':name,'role':role,'offset':off,'size':size,'sha256':sha(payload(name))})
copy(anchor,'anchor');attributes=[];refs=[]
if anchor in entries:
    root=ET.fromstring(payload(anchor));attributes=[{'tag':node.tag,'attributes':dict(node.attrib)} for node in root.iter()];refs=sorted({v for node in root.iter() for v in node.attrib.values() if v.startswith('data/') and v.endswith(('.png','.xml'))})
for name in refs[:8]:copy(name,'anchor_attribute_reference')
matches=[];text_files=text_bytes=0
for name in sorted(entries):
    if name.endswith(('.lua','.xml','.csv','.txt')):
        data=payload(name);text_files+=1;text_bytes+=len(data)
        if anchor.encode() in data:matches.append({'name':name,'occurrences':data.count(anchor.encode())})
for item in matches[:8]:copy(item['name'],'exact_literal_reference')
corpus=ROOT/'data/corpus.json';assert sha(corpus.read_bytes())=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';out={'status':'COMPLETE_N196_BOUNDED_ASSET_REVIEW','archive':str(source),'archive_sha256':sha(b),'entry_count':count,'index_end':end,'anchor':anchor,'anchor_attributes':attributes,'attribute_references':refs,'literal_matches':matches,'text_files_scanned':text_files,'text_bytes_scanned':text_bytes,'copied':copied,'unknown_or_capped':skipped,'truncated_attribute_refs':max(0,len(refs)-8),'truncated_literal_files':max(0,len(matches)-8),'code_sha256':sha((P/'run.py').read_bytes()),'protocol_sha256':sha((P/'PROTOCOL.md').read_bytes()),'corpus_sha256':sha(corpus.read_bytes()),'scope':'Exact packaged asset/attribute and literal references only. No authoring algorithm or cryptanalytic result inferred.'};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
