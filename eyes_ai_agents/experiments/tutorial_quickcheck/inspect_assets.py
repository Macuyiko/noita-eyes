"""Small read-only tutorial asset check, not a ciphertext experiment."""
import hashlib,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent
source=Path('D:/SteamLibrary/steamapps/common/Noita/data/data.wak');blob=source.read_bytes();zero,count,data_start,reserved=struct.unpack_from('<4I',blob);assert zero==reserved==0
pos=16;entries=[]
for _ in range(count):
    offset,size,n=struct.unpack_from('<3I',blob,pos);pos+=12;name=blob[pos:pos+n].decode('utf8');pos+=n;assert offset>=data_start and offset+size<=len(blob);entries.append((name,offset,size))
assert pos==data_start and len({e[0] for e in entries})==count
paths=[name for name,_,_ in entries if any(key in name.lower() for key in ('tutorial','controls','keybind','rubedo','kick','rune'))];selected=[]
for name,offset,size in entries:
    data=blob[offset:offset+size]
    direct=name in {'data/wang_tiles/tutorial.png','data/entities/buildings/controls_f_trigger.xml','data/scripts/buildings/controls_f_trigger.lua','data/entities/particles/image_emitters/controls_f.xml','data/particles/image_emitters/controls_f.png','data/particles/image_emitters/controls_stickpress.png','data/biome_impl/mountain/hall_background.png','data/biome_impl/mountain/hall_background_gamepad_updated.png','data/buildings_gfx/runes.png','data/buildings_gfx/runes.xml'} or (name.endswith(('.lua','.xml','.csv')) and any(needle in data.lower() for needle in (b'tutorial.png',b'rubedo',b'tutorial_controls',b'tutorial_kick',b'controls_f')))
    if direct:
        target=P/'assets'/name;assert target.resolve().is_relative_to((P/'assets').resolve());target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);selected.append({'name':name,'size':size,'sha256':hashlib.sha256(data).hexdigest(),'local':str(target.resolve())})
out={'source':str(source),'source_sha256':hashlib.sha256(blob).hexdigest(),'entries':count,'data_start':data_start,'matching_names':paths,'selected':selected,'scope':'Literal tutorial asset/direct-reference inspection only; no game execution/settings edits/corpus analysis or cipher inference.'};(P/'assets.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
