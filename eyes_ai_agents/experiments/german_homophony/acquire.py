import hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent
url='https://www.gutenberg.org/cache/epub/77905/pg77905.txt'
with urllib.request.urlopen(url,timeout=40) as r:
    raw=r.read();receipt={'url':url,'final_url':r.url,'status':r.status,'content_type':r.headers.get('Content-Type'),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
(P/'de.txt').write_bytes(raw);(P/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
