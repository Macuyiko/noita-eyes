"""Native glyph reference sheet only; no OCR, fitted reading or cipher test."""
import hashlib,json,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
folder=Path('D:/SteamLibrary/steamapps/common/Noita/data/fonts')
xml=folder/'font_pixel_runes.xml';png=folder/'font_pixel_runes.png';atlas=Image.open(png).convert('RGBA')
chars={int(c.attrib['id']):c.attrib for c in ET.parse(xml).getroot().iter() if 'id' in c.attrib}
native=ROOT/'experiments/tutorial_quickcheck/assets/data/biome_impl/mountain/hall_background.png';im=Image.open(native).convert('RGBA')
canvas=Image.new('RGBA',(800,1050),'#20242c');draw=ImageDraw.Draw(canvas)
for x,label,box in [(8,'F: native lower carving',(138,408,182,429)),(420,'I: native lower carving',(183,408,218,429))]:
    draw.text((x,6),label,fill='white');crop=im.crop(box);canvas.alpha_composite(crop.resize((crop.width*8,crop.height*8),Image.Resampling.NEAREST),(x,26))
draw.text((8,207),'Native font_pixel_runes: literal ASCII IDs 32..126 (reference only)',fill='white')
entries=[]
for k,code in enumerate(range(32,127)):
    x=80*(k%10)+6;y=232+80*(k//10)
    draw.text((x,y),f'{code} '+('SPACE' if code==32 else chr(code)),fill='#b8cbe0')
    if code not in chars:
        draw.text((x,y+14),'NO ENTRY',fill='#b8cbe0');entries.append(dict(code=code,status='NO_ENTRY'));continue
    attrs=chars[code]
    bx,by,w,h=[int(attrs[a]) for a in ('rect_x','rect_y','rect_w','rect_h')]
    glyph=atlas.crop((bx,by,bx+w,by+h));canvas.alpha_composite(glyph.resize((w*5,h*5),Image.Resampling.NEAREST),(x,y+14))
    entries.append(dict(code=code,attrs=attrs))
canvas.save(P/'reference.png')
out=dict(code_sha256=sha(Path(__file__)),font_xml_sha256=sha(xml),font_png_sha256=sha(png),background_sha256=sha(native),view_sha256=sha(P/'reference.png'),entries=entries,scope='Faithfulnativepixelreference/noOCR-wordchoice-translation-absenceclaim; ASCIIselectiondisplayonly/notcipheralphabetcap')
(P/'receipt.json').write_text(json.dumps(out,indent=2)+'\n');print('RenderedASCIIreferencewithmissingentriesexplicit alongside two native carving crops; no text decoded')
