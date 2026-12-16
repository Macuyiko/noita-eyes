import hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent
url='https://git.ignore.pl/noita-eyes/plain/alphabets.lua?id=b36d8775dfaa1dec68702d27484300ebe3870213'
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Eyes-source-review/1.0'}),timeout=10) as response:
    b=response.read(131073);assert len(b)<=131072
    (P/'alphabets.lua').write_bytes(b)
    r=dict(url=url,status=response.status,content_type=response.headers.get('Content-Type'),bytes=len(b),
           sha256=hashlib.sha256(b).hexdigest(),plan_sha256=hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest(),
           code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(P/'source.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
