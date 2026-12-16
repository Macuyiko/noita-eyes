import gzip,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent/'result.json';raw=p.read_bytes();out=p.with_suffix('.json.gz')
assert not out.exists();packed=gzip.compress(raw,compresslevel=9,mtime=0);assert gzip.decompress(packed)==raw;out.write_bytes(packed)
receipt={'uncompressed_bytes':len(raw),'uncompressed_sha256':hashlib.sha256(raw).hexdigest(),'compressed_bytes':len(packed),'compressed_sha256':hashlib.sha256(packed).hexdigest(),'method':'gzip level9 mtime0; exact original JSON bytes retained losslessly; remove uncompressed duplicate only after readback validation'}
assert gzip.decompress(out.read_bytes())==raw
out.with_name('pack.json').write_text(json.dumps(receipt,indent=2)+'\n');p.unlink();print(json.dumps(receipt))
