import hashlib,json,re
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_bytes())
assert r['code_sha256']==sha((P/'run.py').read_bytes()) and r['plan_sha256']==sha((P/'PLAN.md').read_bytes())
assert r['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes())
raw=Path(r['source']).read_bytes();assert sha(raw)==r['wak_sha256']
# Separate index walk with integer byte slices, checking every selected range.
count=int.from_bytes(raw[4:8],'little');start=int.from_bytes(raw[8:12],'little');offset=16;entries={}
for _ in range(count):
    data=int.from_bytes(raw[offset:offset+4],'little');size=int.from_bytes(raw[offset+4:offset+8],'little');n=int.from_bytes(raw[offset+8:offset+12],'little');offset+=12
    name=raw[offset:offset+n].decode();offset+=n
    assert start<=data<=data+size<=len(raw) and name not in entries;entries[name]=raw[data:data+size]
assert offset==start
assert len(r['assets'])==8 and all(a['status']=='READ' for a in r['assets'])
for a in r['assets']:
    b=(P/'assets'/a['name']).read_bytes();assert b==entries[a['name']] and len(b)==a['size'] and sha(b)==a['sha256']
for name,h in r['backgrounds'].items():
    b=(ROOT/name).read_bytes();native='data/'+name.replace('\\','/').split('/assets/data/',1)[1];assert b==entries[native] and sha(b)==h
scriptpath=ROOT/'experiments/tutorial_quickcheck/assets/data/scripts/biomes/mountain/mountain_hall.lua'
script=scriptpath.read_bytes();assert script==entries['data/scripts/biomes/mountain/mountain_hall.lua']
text=script.decode()
block=re.search(r'function spawn_i\(.*?\nend',text,re.S).group()
assert 'GameGetIsGamepadConnected() == false' in block and 'controls_i.xml' in block and 'controls_back.xml' in block
for name,png in [('controls_i','controls_i'),('controls_back','controls_back')]:
    xml=ET.fromstring((P/f'assets/data/entities/particles/image_emitters/{name}.xml').read_bytes())
    assert xml.attrib['tags']=='controls_i' and xml.find('ParticleEmitterComponent').attrib['image_animation_file']==f'data/particles/image_emitters/{png}.png'
xml=ET.fromstring((P/'assets/data/entities/buildings/controls_i_trigger.xml').read_bytes())
assert xml.find('CollisionTriggerComponent').attrib['required_tag']=='player_unit' and xml.find('LuaComponent').attrib['script_collision_trigger_hit']=='data/scripts/buildings/controls_i_trigger.lua'
assert re.search(r'EntityGetClosestWithTag\(\s*711,\s*-112,\s*"controls_i"\s*\)',(P/'assets/data/scripts/buildings/controls_i_trigger.lua').read_text())
paths=list(r['backgrounds']);images=[Image.open(ROOT/p).convert('RGBA') for p in paths];flat=[list(im.getdata()) for im in images]
assert images[0].size==images[1].size==(512,512)
def changes(box):
    a,b,c,d=box
    return [[x,y] for y in range(b,d) for x in range(a,c) if flat[0][512*y+x]!=flat[1][512*y+x]]
assert changes(r['roi'])==r['changed_pixels'] and changes(r['lower_roi'])==r['lower_changed_pixels']==[]
picture=Image.open(P/'comparison.png').convert('RGBA');assert sha((P/'comparison.png').read_bytes())==r['comparison_sha256']
pixels=list(picture.getdata());width=picture.width;x0,y0,x1,y1=r['roi'];checked=0
for i in (0,1):
    for y in range(y1-y0):
        for x in range(x1-x0):
            color=flat[i][512*(y0+y)+x0+x];alpha=color[3]
            expected=tuple((color[k]*alpha+(17,20,24)[k]*(255-alpha)+127)//255 for k in range(3))+(255,)
            for dy in range(6):
                for dx in range(6):assert pixels[width*(26+6*y+dy)+i*222+6*x+dx]==expected;checked+=1
out=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),placement_script_sha256=sha(script),selected_assets=8,changed_pixels=len(r['changed_pixels']),lower_changed_pixels=0,enlargement_pixels_verified=checked,scope='Currentnativeassets/directscriptreferences/PNGpixels; sharedPillowdecoder/manualsemanticinspection; no actualbinding-orEyesconnectionproof')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
