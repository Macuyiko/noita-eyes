import hashlib,io,json,struct,xml.dom.minidom as DOM
from pathlib import Path
from PIL import Image,__version__
P=Path(__file__).resolve().parent;R=P.parent.parent;GAME=Path('D:/SteamLibrary/steamapps/common/Noita');FONT=GAME/'data/fonts'
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_text());deps=[R/'data/corpus.json',P/'run.py',P/'PLAN.md',P/'SCHEMA_AMENDMENT.md']
for field,p in zip(['corpus_sha256','code_sha256','plan_sha256','schema_amendment_sha256'],deps):assert r[field]==sha(p.read_bytes())
assert sum(map(len,json.loads(deps[0].read_text())['full'].values()))==1036
def packed(im,rect):
    x,y,w,h=rect;assert 0<=x<=x+w<=im.width and 0<=y<=y+h<=im.height
    pix=im.load();points=[(a,b) for b in range(h) for a in range(w) if pix[x+a,y+b][3]]
    if not points:return dict(blank=True,width=0,height=0,sha256=sha(b''))
    left=min(a for a,b in points);right=max(a for a,b in points)+1;top=min(b for a,b in points);bottom=max(b for a,b in points)+1
    data=bytearray()
    for b in range(top,bottom):
        for a in range(left,right):
            p=pix[x+a,y+b];data.extend(p if p[3] else (0,0,0,0))
    return dict(blank=False,width=right-left,height=bottom-top,sha256=sha(struct.pack('<II',right-left,bottom-top)+data))
im=Image.new('RGBA',(83,1));im.putdata([(a+1,0,0,255) for a in range(83)]);assert len({packed(im,[a,0,1,1])['sha256'] for a in range(83)})==83
im.putpixel((82,0),im.getpixel((0,0)));assert len({packed(im,[a,0,1,1])['sha256'] for a in range(83)})==82
im.putpixel((82,0),(0,0,0,0));assert sum(not packed(im,[a,0,1,1])['blank'] for a in range(83))==82
paths=sorted(FONT.glob('*.xml'));expected=[(str(p),p.read_bytes()) for p in paths];deps.extend(paths)
wak=GAME/'data/data.wak';data=wak.read_bytes();assert sha(data)==r['wak_sha256'];deps.append(wak);f=io.BytesIO(data)
def integer():return int.from_bytes(f.read(4),'little')
assert integer()==0;count=integer();end=integer();assert integer()==0;inside=[]
for _ in range(count):
    offset=integer();size=integer();n=integer();name=f.read(n).decode();assert end<=offset<=offset+size<=len(data)
    if name.startswith('data/fonts/') and name.endswith('.xml'):inside.append(('WAK:'+name,data[offset:offset+size]))
assert f.tell()==end and len(paths)==r['loose_descriptors'] and len(inside)==r['wak_font_descriptors']
expected.extend(inside);assert len(expected)==len(r['records'])
for (name,payload),record in zip(expected,r['records']):
    assert record['name']==name and record['sha256']==sha(payload);root=DOM.parseString(payload).documentElement
    assert root.tagName in ['FontData','Font'] and record['status']=='PARSED'
    texture=root.getElementsByTagName('Texture')[0];reference=''.join(x.data for x in texture.childNodes if x.nodeType==x.TEXT_NODE).strip();path=(GAME/reference).resolve();assert path.is_relative_to(FONT.resolve()) and path.suffix=='.png'
    assert str(path)==record['texture'] and sha(path.read_bytes())==record['texture_sha256'];deps.append(path);im=Image.open(path).convert('RGBA');assert list(im.size)==record['texture_size']
    nodes=[x for x in root.childNodes if x.nodeType==x.ELEMENT_NODE and x.tagName in ['Char','QuadChar']];assert nodes
    rows=[];representatives={}
    for node in nodes:
        rect=[int(node.getAttribute(key)) for key in ['rect_x','rect_y','rect_w','rect_h']];shape=packed(im,rect);code=int(node.getAttribute('id'));rows.append(dict(id=code,rectangle=rect,glyph=shape));representatives.setdefault((shape['blank'],shape['width'],shape['height'],shape['sha256']),code)
    assert rows==record['glyphs'] and list(representatives.values())==record['representative_ids']
    ids=[x['id'] for x in rows];blank=sum(x['glyph']['blank'] for x in rows);counts=dict(records=len(rows),unique_ids=len(set(ids)),visible_records=len(rows)-blank,blank_records=blank,distinct_visible=sum(not key[0] for key in representatives),distinct_including_blank=len(representatives))
    assert counts==record['counts'] and record['candidate83']==(len(ids)==len(set(ids))==83 or len(representatives)==83)
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies={str(p):sha(p.read_bytes()) for p in dict.fromkeys(deps)},pillow_version=__version__,descriptors=len(expected),candidates83=[x['name'] for x in r['records'] if x.get('candidate83')],scope='Independent XML/extent/packing logic, shared Pillow PNG decoder; binary generated fonts unparsed')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='dependencies'}))
