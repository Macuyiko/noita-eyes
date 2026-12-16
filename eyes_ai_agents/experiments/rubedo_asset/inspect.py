"""Faithful native-pixel inspection views; no semantic image transformation."""
import hashlib,json
from pathlib import Path
import PIL
from PIL import Image
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((P/'assets.json').read_text())
for item in manifest['selected']:assert sha(P/'assets'/item['name'])==item['sha256']
a=P/'assets/data/biome_impl/mountain/left_entrance_background.png'
b=P/'assets/data/biome_impl/mountain/left_entrance_background_gamepad.png'
keyboard=Image.open(a).convert('RGBA');gamepad=Image.open(b).convert('RGBA');assert keyboard.size==gamepad.size==(512,512)
# Rectangles selected from inspecting the identified WASD stone, before the
# keyboard/gamepad equality comparison. Native half-open pixel coordinates.
roi=(156,350,194,403)
ka=keyboard.crop(roi);gb=gamepad.crop(roi)
changed=sum(x!=y for x,y in zip(ka.getdata(),gb.getdata(),strict=True))
views=[('full_stone_inspection.png',(148,316,212,457),5),('emblem_inspection.png',(158,360,198,397),10)]
for name,box,scale in views:
    keyboard.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale),Image.Resampling.NEAREST).save(P/name)
result=dict(asset_manifest_sha256=sha(P/'assets.json'),code_sha256=sha(Path(__file__)),pillow=PIL.__version__,native_dimensions=keyboard.size,lower_carving_roi=roi,roi_coordinate_system='native PNG pixels, zero-based half-open (left,top,right,bottom)',roi_changed_pixels=changed,keyboard_roi_rgba_sha256=hashlib.sha256(ka.tobytes()).hexdigest(),gamepad_roi_rgba_sha256=hashlib.sha256(gb.tobytes()).hexdigest(),views=[dict(path=name,box=box,scale=scale,sha256=sha(P/name)) for name,box,scale in views],interpretation='Manual visual observation: three vertically stacked overlapping eye shapes. No independent verification of RUBEDO rune reading, artist attribution, or cipher/sentinel connection.')
(P/'inspection.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
