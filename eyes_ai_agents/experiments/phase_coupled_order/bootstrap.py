"""Pin unchanged local estimator; derive only a fresh source-seed namespace."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'known_ring_order';EST=HERE.parent/'stationary_wheel'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=(OLD/'common.py').read_bytes();assert source.count(b'N128|')==1;derived=source.replace(b'N128|',b'N130|');(HERE/'common.py').write_bytes(derived)
receipt=dict(common_source_sha256=hashlib.sha256(source).hexdigest(),common_derived_sha256=hashlib.sha256(derived).hexdigest(),estimator={f:sha(EST/f) for f in ['PROTOCOL.md','common.py','kernel.py','optimizer.py','worker.py','check.py']},old_common=str(OLD/'common.py'),estimator_directory=str(EST))
with (HERE/'derivation.json').open('x') as f:json.dump(receipt,f,indent=2)
print('N130 source namespace derived; N129 estimator bytes pinned unchanged.')
