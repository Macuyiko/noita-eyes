"""Draw a new data schematic; does not edit or reproduce the native artwork."""
import hashlib,json
from pathlib import Path
import PIL
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
r=json.loads((P/'result.json').read_text());record=next(x for x in r['records'] if x['panel']=='E4')
glyphs={(row,col):digit for row,col,digit in record['glyphs']}
xy=lambda p:(40+12*(2*p[1]+p[0]%2),92+24*p[0])
width=max(xy(p)[0] for p in glyphs)+42;height=max(xy(p)[1] for p in glyphs)+76
im=Image.new('RGB',(max(1020,width),height),'white');draw=ImageDraw.Draw(im)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
draw.text((22,15),'E4: zero canonical 000 symbols, six overlapping all-forward-eye triangles',font=font,fill='#152638')
draw.text((22,44),'New schematic from the full corpus. Pale blue = canonical tiling; pink = overlapping 000.',font=small,fill='#425266')
for item in record['zero_triangles']:assert not item['canonical']
# Recover every canonical triple's node ownership directly from the core coordinate formula.
rows=sorted({row for row,col in glyphs})
for row in rows[::2]:
    for q in range(100):
        for tri in [[(row,3*q),(row,3*q+1),(row+1,3*q)],[(row+1,3*q+2),(row+1,3*q+1),(row,3*q+2)]]:
            if all(p in glyphs for p in tri):draw.polygon([xy(p) for p in tri],fill='#f0f6fc',outline='#c5d7e9')
for item in record['zero_triangles']:
    draw.polygon([xy(p) for p in item['glyph_coordinates']],fill='#ffe0f0',outline='#c02c7d',width=2)
highlight={tuple(p) for item in record['zero_triangles'] for p in item['glyph_coordinates']}
offsets={0:(0,0),1:(0,-2),2:(3,0),3:(0,2),4:(-3,0)}
for p,digit in glyphs.items():
    x,y=xy(p);color='#9d145c' if p in highlight else '#30465b'
    draw.ellipse((x-7,y-4,x+7,y+4),fill='white',outline=color,width=1)
    dx,dy=offsets[digit];draw.ellipse((x+dx-1.5,y+dy-1.5,x+dx+1.5,y+dy+1.5),fill=color)
draw.text((22,height-40),'All 357 E4 glyphs shown. The highlighted triangles cross canonical symbol boundaries.',font=small,fill='#425266')
out=P/'e4_zero_mesh.png';im.save(out)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(P/'figure_receipt.json').write_text(json.dumps(dict(result_sha256=sha(P/'result.json'),code_sha256=sha(Path(__file__)),image_sha256=sha(out),pillow=PIL.__version__,glyphs=len(glyphs),kind='New schematic, not a native artwork edit'),indent=2)+'\n')
print(str(out))
