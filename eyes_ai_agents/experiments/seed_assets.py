"""Read-only asset scan. No archive decompression."""
from pathlib import Path
import hashlib,json,re,os
src=Path(__file__)
root=Path(r'C:\Users\Seppe\Desktop\eyes\assets_temp\noita-data')
assert root.is_dir()
keys={'state':234899046,'prev':816101205,'next':873322936,'placement':239847392}
terms={}
for k,n in keys.items():
 for v in [str(n),format(n,'x'),format(n,'X')]:
  for enc in ['ascii','utf-16-le','utf-16-be']:terms[v.encode(enc)]=(k,enc)
 for order in ['little','big']:terms[n.to_bytes(4,order)]=(k,order)
pat=re.compile(b'|'.join(map(re.escape,terms)))
hits=[];errors=[];manifest=hashlib.sha256();count=size=0
def err(e):errors.append(str(e))
for folder,dirs,files in os.walk(root,onerror=err):
 dirs.sort()
 for name in sorted(files):
  f=Path(folder)/name
  rel=f.relative_to(root).as_posix()
  try:
   with f.open('rb') as h:
    sha=hashlib.sha256();tail=b'';off=0
    for b in iter(lambda:h.read(4<<20),b''):
     sha.update(b);chunk=tail+b
     for m in pat.finditer(chunk):
      if m.end()>len(tail):hits.append((rel,off-len(tail)+m.start(),*terms[m[0]]))
     tail=chunk[-32:];off+=len(b)
   if pat.search(rel.encode()):hits.append((rel,-1,'filename','path'))
   manifest.update(rel.encode()+b'\0'+sha.digest());count+=1;size+=off
  except OSError as e:err(e)
out=dict(root=str(root),keys=keys,count=count,size=size,hits=hits,errors=errors,tree=manifest.hexdigest(),script=hashlib.sha256(src.read_bytes()).hexdigest())
src.with_suffix('.json').write_text(json.dumps(out,indent=2))
print(out)
