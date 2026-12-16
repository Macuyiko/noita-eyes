import hashlib
import json
import struct
from pathlib import Path

p = Path(__file__).resolve().parent
r = json.loads((p/'report.json').read_text())
b = Path(r['source']).read_bytes()
sha = lambda v: hashlib.sha256(v).hexdigest()
assert sha(b) == r['source_sha256']
def offset(v):
    for s in r['pe']['sections']:
        base = r['pe']['base'] + s['rva']
        if base <= v < base+s['size']:
            return s['offset']+v-base
    raise ValueError(hex(v))
out = []
for v,fmt in [(0x1053510,'d'),(0x1053be0,'d'),(0x1053f20,'f'),
              (0x1053e24,'f'),(0x1053dfc,'f')]:
    off=offset(v);raw=b[off:off+struct.calcsize(fmt)]
    out.append(dict(va=v,file_offset=off,bytes=raw.hex(),format=fmt,value=struct.unpack('<'+fmt,raw)[0]))
v=0x1008f84;off=offset(v);end=b.find(b'\0',off,off+128)
assert end>=off
raw=b[off:end+1]
out.append(dict(va=v,file_offset=off,bytes=raw.hex(),format='ASCII_NUL',value=raw[:-1].decode('ascii')))
result=dict(values=out,source_sha256=sha(b),report_sha256=sha((p/'report.json').read_bytes()),
            plan_with_addendum_sha256=sha((p/'PLAN.md').read_bytes()),code_sha256=sha(Path(__file__).read_bytes()))
(p/'data.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(out))
