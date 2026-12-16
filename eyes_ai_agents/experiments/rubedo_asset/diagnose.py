"""Post-comparison diagnostic; preserves the original 30-pixel mismatch."""
import hashlib,json,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;F=Path('D:/SteamLibrary/steamapps/common/Noita/data/fonts')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
xml=F/'font_pixel_runes.xml';png=F/'font_pixel_runes.png';atlas=Image.open(png).convert('RGBA')
byid={int(e.get('id')):e.attrib for e in ET.parse(xml).getroot().iter() if e.get('id') is not None}
canvas=Image.new('RGB',(520,420),'#222222');draw=ImageDraw.Draw(canvas);records=[]
for label,word,y in [('Font uppercase RUBEDO','RUBEDO',24),('Font lowercase rubedo','rubedo',132)]:
    out=Image.new('RGBA',(sum(int(byid[ord(c)]['width']) for c in word),11));x=0
    for c in word:
        a=byid[ord(c)];bx,by,w,h=[int(a[k]) for k in ['rect_x','rect_y','rect_w','rect_h']]
        out.alpha_composite(atlas.crop((bx,by,bx+w,by+h)),(x,0));x+=int(a['width'])
    enlarged=out.resize((out.width*8,88),Image.Resampling.NEAREST);draw.text((8,y-18),label,fill='white');canvas.paste(enlarged,(8,y),enlarged)
    records.append(dict(label=label,chars=[dict(char=c,attributes=byid[ord(c)]) for c in word]))
paths=[P/'assets/data/biome_impl/mountain'/n for n in ['left_entrance_background.png','left_entrance_background_gamepad.png']]
a,b=[Image.open(p).convert('RGBA') for p in paths]
for im,x,label in [(a,8,'Keyboard label'),(b,270,'Controller label')]:
    view=im.crop((165,349,192,362)).resize((216,104),Image.Resampling.NEAREST);draw.text((x,243),label,fill='white');canvas.paste(view,(x,265),view)
canvas.save(P/'label_inspection.png')
pts=[(x,y) for y in range(350,403) for x in range(156,194) if a.getpixel((x,y))!=b.getpixel((x,y))]
result=dict(scope='Post-initial-comparison diagnostic; original ROI and its30differences retained. Only supplied RUBEDO/rubedo font references inspected; no glyph/OCR fit.',initial_inspection_sha256=sha(P/'inspection.json'),code_sha256=sha(Path(__file__)),font_xml_sha256=sha(xml),font_png_sha256=sha(png),font_references=records,changed_points=pts,changed_bbox=[min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts)+1,max(y for x,y in pts)+1],view_sha256=sha(P/'label_inspection.png'))
(P/'difference_diagnostic.json').write_text(json.dumps(result,indent=2)+'\n');print('Recorded original30changed pixels and literal rune-font reference; no exact text-reading assertion.')
