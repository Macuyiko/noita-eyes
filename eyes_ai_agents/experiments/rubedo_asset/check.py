import hashlib,json
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'assets.json').read_text());a=json.loads((P/'inspection.json').read_text());d=json.loads((P/'difference_diagnostic.json').read_text())
b=Path(r['source']).read_bytes();assert sha(b)==r['source_sha256']
assert r['code_sha256']==sha((P/'extract.py').read_bytes()) and r['plan_sha256']==sha((P/'PLAN.md').read_bytes())
count=int.from_bytes(b[4:8],'little');start=int.from_bytes(b[8:12],'little');at=16;found={}
for _ in range(count):
    off=int.from_bytes(b[at:at+4],'little');size=int.from_bytes(b[at+4:at+8],'little');n=int.from_bytes(b[at+8:at+12],'little');at+=12
    name=b[at:at+n].decode();at+=n
    if name in {x['name'] for x in r['selected']}:found[name]=(off,size)
assert at==start and count==r['entries'] and len(found)==6
for x in r['selected']:
    assert found[x['name']]==(x['offset'],x['bytes'])
    member=b[x['offset']:x['offset']+x['bytes']];assert sha(member)==x['sha256'] and (P/'assets'/x['name']).read_bytes()==member
assert a['asset_manifest_sha256']==sha((P/'assets.json').read_bytes()) and a['code_sha256']==sha((P/'inspect.py').read_bytes())
assert d['initial_inspection_sha256']==sha((P/'inspection.json').read_bytes()) and d['code_sha256']==sha((P/'diagnose.py').read_bytes())
paths=[P/'assets/data/biome_impl/mountain'/n for n in ['left_entrance_background.png','left_entrance_background_gamepad.png']]
keyboard,gamepad=[Image.open(p).convert('RGBA') for p in paths];roi=a['lower_carving_roi'];left,top,right,bottom=roi
images=[list(im.getdata()) for im in [keyboard,gamepad]];width=keyboard.width
streams=[bytes(c for y in range(top,bottom) for x in range(left,right) for c in pixels[y*width+x]) for pixels in images]
assert sha(streams[0])==a['keyboard_roi_rgba_sha256'] and sha(streams[1])==a['gamepad_roi_rgba_sha256']
pts=[[x,y] for y in range(top,bottom) for x in range(left,right) if images[0][y*width+x]!=images[1][y*width+x]]
assert len(pts)==a['roi_changed_pixels']==30 and pts==d['changed_points']
assert d['changed_bbox']==[min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts)+1,max(y for x,y in pts)+1]==[167,351,190,361]
for view in a['views']:
    path=P/view['path'];assert sha(path.read_bytes())==view['sha256'];im=Image.open(path).convert('RGBA');x0,y0,x1,y1=view['box'];scale=view['scale']
    assert im.size==((x1-x0)*scale,(y1-y0)*scale)
    for y in range(im.height):
        for x in range(im.width):assert im.getpixel((x,y))==images[0][(y0+y//scale)*width+x0+x//scale]
font=Path('D:/SteamLibrary/steamapps/common/Noita/data/fonts')
assert sha((font/'font_pixel_runes.xml').read_bytes())==d['font_xml_sha256'] and sha((font/'font_pixel_runes.png').read_bytes())==d['font_png_sha256']
assert sha((P/'label_inspection.png').read_bytes())==d['view_sha256']
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),assets_sha256=sha((P/'assets.json').read_bytes()),inspection_sha256=sha((P/'inspection.json').read_bytes()),diagnostic_sha256=sha((P/'difference_diagnostic.json').read_bytes()),source_sha256=r['source_sha256'],changed_pixels=30,changed_bbox=d['changed_bbox'],limitations='Source-byte and faithful-view audit only. Shared Pillow decoder, no formal emblem semantics/rune translation/artist-attribution verification.')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
