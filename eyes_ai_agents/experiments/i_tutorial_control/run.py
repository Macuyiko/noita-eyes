import hashlib,json,struct
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
source=Path('D:/SteamLibrary/steamapps/common/Noita/data/data.wak');raw=source.read_bytes()
assert sha(raw)=='c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3'
zero,count,start,reserved=struct.unpack_from('<4I',raw);assert zero==reserved==0
cursor=16;index={}
for _ in range(count):
    off,size,n=struct.unpack_from('<3I',raw,cursor);cursor+=12;name=raw[cursor:cursor+n].decode();cursor+=n
    assert off>=start and off+size<=len(raw) and name not in index;index[name]=(off,size)
assert cursor==start
names=['data/entities/particles/image_emitters/controls_i.xml','data/particles/image_emitters/controls_i.png','data/entities/particles/image_emitters/controls_back.xml','data/particles/image_emitters/controls_back.png','data/entities/buildings/controls_i_trigger.xml','data/scripts/buildings/controls_i_trigger.lua','data/entities/buildings/controls_inventory_trigger.xml','data/scripts/buildings/controls_inventory_trigger.lua']
assets=[]
for name in names:
    if name not in index:assets.append(dict(name=name,status='UNREAD_NOT_IN_INDEX'));continue
    off,size=index[name];b=raw[off:off+size];dest=P/'assets'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    assets.append(dict(name=name,status='READ',offset=off,size=size,sha256=sha(b)))
    if name.endswith(('.lua','.xml')):print(name+'\n'+b.decode())
old=ROOT/'experiments/tutorial_quickcheck/assets/data/biome_impl/mountain'
paths=[old/'hall_background.png',old/'hall_background_gamepad_updated.png']
images=[Image.open(path).convert('RGBA') for path in paths]
roi=(183,380,218,429);lower=(183,408,218,429)
def differences(box):
    x0,y0,x1,y1=box;changes=[]
    for y in range(y0,y1):
        for x in range(x0,x1):
            if images[0].getpixel((x,y))!=images[1].getpixel((x,y)):changes.append([x,y])
    return changes
changes=differences(roi);lowerchanges=differences(lower)
panel=Image.new('RGBA',(432,320),'#111418');draw=ImageDraw.Draw(panel)
for i,(im,label) in enumerate(zip(images,['Keyboard','Controller'])):
    panel.alpha_composite(im.crop(roi).resize((210,294),Image.Resampling.NEAREST),(i*222,26));draw.text((i*222+3,6),label,fill='white')
panel.save(P/'comparison.png')
out=dict(wak_sha256=sha(raw),source=str(source),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),corpus_sha256=sha((ROOT/'data/corpus.json').read_bytes()),assets=assets,backgrounds={str(path.relative_to(ROOT)):sha(path.read_bytes()) for path in paths},roi=roi,lower_roi=lower,changed_pixels=changes,lower_changed_pixels=lowerchanges,comparison_sha256=sha((P/'comparison.png').read_bytes()),scope='PNGpixelszero-basedhalfopen; noactualbinding-rune-Eyesmeaningclaim')
(P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(roi=roi,changed=len(changes),lower_changed=len(lowerchanges),unread=sum(a['status']!='READ' for a in assets))))
