import hashlib,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent
source=Path('D:/SteamLibrary/steamapps/common/Noita/data/data.wak');b=source.read_bytes()
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3'
names=['data/biome_impl/mountain/left_entrance_background.png','data/biome_impl/mountain/left_entrance_background_gamepad.png','data/scripts/biomes/mountain/mountain_left_entrance.lua','data/entities/particles/image_emitters/controls_wasd.xml','data/particles/image_emitters/controls_wasd.png','data/scripts/buildings/controls_wasd_trigger.lua']
zero,count,start,reserved=struct.unpack_from('<4I',b);assert zero==reserved==0;at=16;selected=[]
for _ in range(count):
    off,size,n=struct.unpack_from('<3I',b,at);at+=12;name=b[at:at+n].decode();at+=n
    assert off>=start and off+size<=len(b)
    if name in names:
        target=P/'assets'/name;assert target.resolve().is_relative_to((P/'assets').resolve());target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b[off:off+size])
        selected.append(dict(name=name,offset=off,bytes=size,sha256=sha(b[off:off+size])))
assert at==start and sorted(x['name'] for x in selected)==sorted(names)
result=dict(source=str(source),source_sha256=sha(b),entries=count,selected=selected,code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()))
(P/'assets.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(selected))
