"""Read-only, named-asset inspection; no ciphertext loading or key search."""
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = Path('D:/SteamLibrary/steamapps/common/Noita/data/data.wak')
NAMES = {
    'data/scripts/biomes/orbrooms/orb_plan.txt',
    'data/scripts/biomes/orbrooms/orbroom_shared.lua',
    'data/scripts/biomes/orbrooms/orbroom_05.lua',
    'data/entities/intro/_00_full.png',
    'data/entities/intro/_01_full.png',
    'data/entities/intro/_02_full.png',
    'data/entities/intro/03_full.png',
    'data/particles/image_emitters/orbrooms/05_01.png',
    'data/particles/image_emitters/orbrooms/07_03.png',
    'data/particles/image_emitters/orbrooms/07_03.xml',
    'data/particles/image_emitters/orbrooms/orbroom_base.xml',
}
blob = SOURCE.read_bytes()
zero, count, data_start, reserved = struct.unpack_from('<4I', blob)
assert zero == reserved == 0
pos = 16
entries = {}
for _ in range(count):
    offset, size, length = struct.unpack_from('<3I', blob, pos)
    pos += 12
    name = blob[pos:pos + length].decode('utf8')
    pos += length
    assert name not in entries and offset >= data_start and offset + size <= len(blob)
    entries[name] = (offset, size)
assert pos == data_start and NAMES <= entries.keys()
selected = []
for name in sorted(NAMES):
    offset, size = entries[name]
    data = blob[offset:offset + size]
    target = ROOT / 'semantic_assets' / name
    assert target.resolve().is_relative_to((ROOT / 'semantic_assets').resolve())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    selected.append(dict(name=name, size=size, sha256=hashlib.sha256(data).hexdigest()))
record = dict(source=str(SOURCE), source_sha256=hashlib.sha256(blob).hexdigest(),
              code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              selected=selected,
              scope='Eleven named installed assets only; no game execution, settings edits, '
                    'historical build authentication, ciphertext analysis or key fitting.')
(ROOT / 'semantic_assets.json').write_text(json.dumps(record, indent=2) + '\n')
print('Copied and hashed eleven named semantic/artwork assets.')
