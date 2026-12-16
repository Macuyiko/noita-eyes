import hashlib,io,json,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda x:hashlib.sha256(x).hexdigest()
r=json.loads((P/'report.json').read_text());raw=Path(r['archive']).read_bytes();assert sha(raw)==r['archive_sha256']=='c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3';f=io.BytesIO(raw)
readint=lambda:int.from_bytes(f.read(4),'little');assert readint()==0;count=readint();end=readint();assert readint()==0;entries={}
for _ in range(count):
    off=readint();size=readint();length=readint();name=f.read(length).decode();assert name not in entries and end<=off<=off+size<=len(raw);entries[name]=(off,size)
assert count==r['entry_count']==14745 and f.tell()==end==r['index_end'];get=lambda name:raw[entries[name][0]:sum(entries[name])]
anchor='data/particles/eye.xml';tree=ET.fromstring(get(anchor));attrs=[{'tag':node.tag,'attributes':node.attrib} for node in tree.iter()];assert attrs==r['anchor_attributes'];refs=sorted({v for node in tree.iter() for v in node.attrib.values() if v.startswith('data/') and v.endswith(('.png','.xml'))});assert refs==r['attribute_references']==['data/particles/eye.png'];matches=[];files=size=0
for name in sorted(entries):
    if name.endswith(('.lua','.xml','.csv','.txt')):
        payload=get(name);files+=1;size+=len(payload);n=payload.count(anchor.encode())
        if n:matches.append({'name':name,'occurrences':n})
assert matches==r['literal_matches']==[] and files==r['text_files_scanned']==5566 and size==r['text_bytes_scanned']==11200144 and not r['unknown_or_capped'] and r['truncated_attribute_refs']==r['truncated_literal_files']==0
assert [v['name'] for v in r['copied']]==[anchor]+refs
for v in r['copied']:assert entries[v['name']]==(v['offset'],v['size']) and get(v['name'])==(P/'assets'/v['name']).read_bytes() and sha(get(v['name']))==v['sha256']
png=get(refs[0]);assert png[:8]==b'\x89PNG\r\n\x1a\n' and png[12:16]==b'IHDR';dimensions=[int.from_bytes(png[16:20],'big'),int.from_bytes(png[20:24],'big')];assert dimensions==[11,11];animation=tree.find('RectAnimation');assert animation.attrib['frame_count']=='1' and animation.attrib['name']=='explosion' and tree.attrib['filename']==refs[0]
assert sha((P/'run.py').read_bytes())==r['code_sha256'] and sha((P/'PROTOCOL.md').read_bytes())==r['protocol_sha256'];corpus=ROOT/'data/corpus.json';d=json.loads(corpus.read_text());assert sha(corpus.read_bytes())==r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(len(d['full'][n]) for n in d['names'])==1036
out={'status':'PASS_N196_BOUNDED_ASSET_EXTRACTION','archive_entries_checked':count,'exact_text_files_scanned':files,'exact_text_bytes_scanned':size,'literal_callers':0,'asset_dimensions':dimensions,'animation_frames':1,'report_sha256':sha((P/'report.json').read_bytes()),'checker_sha256':sha((P/'check.py').read_bytes()),'scope':'Copied bytes/index bounds/XML declaration and exact literal scope checked. Connection to Eyes rendering/authoring unproved; no cryptanalytic inference.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
