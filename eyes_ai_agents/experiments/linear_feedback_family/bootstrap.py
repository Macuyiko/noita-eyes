"""Reproducible small 82->83 label adaptation; no source execution."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'seed_profile_gpu'
receipt=[]
for name in ['gpu.py','profile.cu','preflight.py','cuda_environment.py']:
    source=(OLD/name).read_bytes();text=source.decode()
    if name in ['gpu.py','profile.cu','preflight.py']:
        text=re.sub(r'\b(82|83)\b',lambda m:{'82':'83','83':'84'}[m[0]],text)
    if name=='preflight.py':
        text=text.replace("'PERF_PROTOCOL.md'","'PROTOCOL.md'")
    target=text.encode()
    (HERE/name).write_bytes(target)
    receipt.append(dict(name=name,source_sha256=hashlib.sha256(source).hexdigest(),derived_sha256=hashlib.sha256(target).hexdigest()))
(HERE/'derivation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Four small local files derived; no old workspace imported.')
