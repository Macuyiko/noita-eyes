"""Extract GitHub embedded JSON rawLines as inert normalized text, never import."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
records=[]
def walk(obj,path=()):
    if isinstance(obj,dict):
        if isinstance(obj.get('rawLines'),list):yield path,obj
        for k,v in obj.items():yield from walk(v,path+(k,))
    elif isinstance(obj,list):
        for i,v in enumerate(obj):yield from walk(v,path+(i,))
for name in ['support_min.py','iso_relax.py']:
    file=HERE/(name+'.html');text=file.read_text(encoding='utf-8');found=[];oids=[]
    for script in re.findall(r'<script\b[^>]*type="application/json"[^>]*>(.*?)</script>',text,re.S):
        try:obj=json.loads(script)
        except json.JSONDecodeError:continue
        for path,blob in walk(obj):
            lines=blob['rawLines']
            if lines and all(isinstance(line,str) for line in lines) and name.split('.')[0] in '\n'.join(lines[:3]):found.append((path,blob))
    assert len(found)==1,(name,len(found));path,blob=found[0];lines=blob['rawLines'];target=HERE/(name+'.source.txt');assert not target.exists();target.write_bytes(('\n'.join(lines)+'\n').encode('utf-8'))
    records.append(dict(name=name,html_sha256=sha(file),normalized_source_sha256=sha(target),json_path=list(path),lines=len(lines),blob_keys=sorted(blob),normalization='GitHub JSON rawLines joined with LF plus one final LF; not original byte-ending authentication'))
with (HERE/'extraction.json').open('x') as f:json.dump(records,f,indent=2)
print(json.dumps(records,indent=2))
