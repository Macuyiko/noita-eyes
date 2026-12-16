import hashlib
import json
from pathlib import Path
import sys
import kernel

p=Path(sys.argv[1]);data=json.loads(p.read_text(encoding='utf-8'))
assert set(data)=={'rows','n','H','label_order','seed'} and data['n']==83 and sum(map(len,data['rows']))==946
result=kernel.fit(data);result['input_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
result['code_sha256']={f:hashlib.sha256((Path(__file__).parent/f).read_bytes()).hexdigest() for f in ['kernel.py','worker.py']}
print(json.dumps(result,separators=(',',':')),flush=True)
