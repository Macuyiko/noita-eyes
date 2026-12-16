"""Native-pixel inspection crops; no image synthesis or game edits."""
import hashlib,json
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
P=Path(__file__).resolve().parent;folder=P/'assets/data/biome_impl/mountain'
a=Image.open(folder/'hall_background.png').convert('RGBA');b=Image.open(folder/'hall_background_gamepad_updated.png').convert('RGBA')
detail=(138,380,182,429);lower=(138,408,182,429)
assert a.crop(lower).tobytes()==b.crop(lower).tobytes()
bbox=ImageChops.difference(a.crop(detail).convert('RGB'),b.crop(detail).convert('RGB')).getbbox();assert bbox==(14,11,34,28)
out=Image.new('RGBA',(712,418),'#111418');draw=ImageDraw.Draw(out)
for x,label,src in ((0,'Keyboard artwork',a),(360,'Controller artwork',b)):
    out.alpha_composite(src.crop(detail).resize((352,392),Image.Resampling.NEAREST),(x,26));draw.text((x+8,6),label,fill='white')
out.save(P/'comparison.png')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
result={'coordinates':'PNG pixels (left,top,right,bottom), zero-based half-open; unrelated to ciphertext indices','detail':detail,'lower_identical_region':lower,'rgb_difference_bbox_within_detail':bbox,'source_dimensions':a.size,'source_files':{n:sha(folder/n) for n in ('hall_background.png','hall_background_gamepad_updated.png')},'comparison_sha256':sha(P/'comparison.png'),'scope':'Exact lower-region pixel agreement and visually different control icons, no decipherment/creator-intent inference.'};(P/'comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
