"""Only partial-information payload enters direct completion."""
import hashlib
import json
import sys
from pathlib import Path
import engine

p=Path(sys.argv[1]);data=json.loads(p.read_text(encoding='utf-8'))
assert set(data)=={'rows','n','H','left','cap','alignments','allow_center','budget','wall'}
assert data['n']==83 and data['cap']==26 and data['allow_center'] is False
assert data['budget']==2000000 and data['wall']==120
r=engine.solve(**data)
r['input_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
r['code_sha256']={f:hashlib.sha256((Path(__file__).parent/f).read_bytes()).hexdigest() for f in ['engine.py','worker.py']}
print(json.dumps(r,sort_keys=True,separators=(',',':')),flush=True)
