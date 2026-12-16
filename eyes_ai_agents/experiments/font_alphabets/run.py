import hashlib,json,struct,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent;R=P.parent.parent;GAME=Path('D:/SteamLibrary/steamapps/common/Noita');FONT=GAME/'data/fonts'
sha=lambda b:hashlib.sha256(b).hexdigest()
def glyph(im,rect):
    x,y,w,h=rect;assert 0<=x<=x+w<=im.width and 0<=y<=y+h<=im.height
    crop=im.crop((x,y,x+w,y+h)).convert('RGBA');box=crop.getchannel('A').getbbox()
    if box is None:return dict(blank=True,width=0,height=0,sha256=sha(b''))
    crop=crop.crop(box);pixels=[p if p[3] else (0,0,0,0) for p in crop.getdata()];packed=bytes(v for p in pixels for v in p)
    return dict(blank=False,width=crop.width,height=crop.height,sha256=sha(struct.pack('<II',crop.width,crop.height)+packed))
def process(name,payload):
    root=ET.fromstring(payload)
    if root.tag not in ['FontData','Font']:return dict(name=name,sha256=sha(payload),status='UNRECOGNIZED_XML',root=root.tag)
    texture=root.findtext('Texture').strip();path=(GAME/texture).resolve();assert path.is_relative_to(FONT.resolve()) and path.suffix.lower()=='.png'
    data=path.read_bytes();assert len(data)<=16*1024**2
    im=Image.open(path).convert('RGBA');records=[];seen={}
    nodes=[node for node in root if node.tag in ['QuadChar','Char']]
    if not nodes:return dict(name=name,sha256=sha(payload),status='UNRECOGNIZED_CHARACTER_SCHEMA',root=root.tag)
    for node in nodes:
        a=node.attrib;rect=[int(a[k]) for k in ['rect_x','rect_y','rect_w','rect_h']];shape=glyph(im,rect);key=(shape['blank'],shape['width'],shape['height'],shape['sha256']);code=int(a['id'])
        seen.setdefault(key,code);records.append(dict(id=code,rectangle=rect,glyph=shape))
    ids=[x['id'] for x in records];nonblank=[key for key in seen if not key[0]];blank=sum(x['glyph']['blank'] for x in records)
    counts=dict(records=len(records),unique_ids=len(set(ids)),visible_records=len(records)-blank,blank_records=blank,distinct_visible=len(nonblank),distinct_including_blank=len(seen))
    return dict(name=name,sha256=sha(payload),status='PARSED',texture=str(path),texture_sha256=sha(data),texture_size=list(im.size),counts=counts,glyphs=records,representative_ids=list(seen.values()),candidate83=len(ids)==len(set(ids))==83 or len(seen)==83)
def main():
    im=Image.new('RGBA',(83,1));im.putdata([(i+1,0,0,255) for i in range(83)]);assert len({glyph(im,[i,0,1,1])['sha256'] for i in range(83)})==83
    im.putpixel((82,0),im.getpixel((0,0)));assert len({glyph(im,[i,0,1,1])['sha256'] for i in range(83)})==82
    im.putpixel((82,0),(0,0,0,0));assert sum(not glyph(im,[i,0,1,1])['blank'] for i in range(83))==82
    cp=R/'data/corpus.json';assert sha(cp.read_bytes())=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,json.loads(cp.read_text())['full'].values()))==1036
    files=sorted(FONT.glob('*.xml'));assert sum(p.stat().st_size for p in files)<=2*1024**2
    records=[process(str(p),p.read_bytes()) for p in files]
    wakpath=GAME/'data/data.wak';b=wakpath.read_bytes();assert sha(b)=='c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3';zero,n,end,reserved=struct.unpack_from('<4I',b);assert zero==reserved==0;pos=16;selected=[]
    for _ in range(n):
        offset,size,k=struct.unpack_from('<3I',b,pos);pos+=12;name=b[pos:pos+k].decode();pos+=k;assert offset>=end and offset+size<=len(b)
        if name.startswith('data/fonts/') and name.endswith('.xml'):selected.append((name,b[offset:offset+size]))
    assert pos==end
    records.extend(process('WAK:'+name,payload) for name,payload in selected)
    result=dict(corpus_sha256=sha(cp.read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),schema_amendment_sha256=sha((P/'SCHEMA_AMENDMENT.md').read_bytes()),wak_sha256=sha(b),wak_font_descriptors=len(selected),loose_descriptors=len(files),records=records)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([dict(name=Path(x['name']).name,status=x['status'],counts=x.get('counts'),candidate83=x.get('candidate83')) for x in records]))
if __name__=='__main__':main()
