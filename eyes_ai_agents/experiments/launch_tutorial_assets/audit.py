from hashlib import sha1, sha256
import json
from pathlib import Path
from struct import unpack_from

here = Path(__file__).resolve().parent
saved = json.loads((here/"result.json").read_bytes())
for name, digest in saved["hashes"].items():
    assert sha256(Path(name).read_bytes()).hexdigest() == digest
archives = [Path(name) for name in saved["hashes"] if name.endswith("data.wak")]
manifest = next(Path(name) for name in saved["hashes"] if name.endswith("2326595580679356504.manifest"))
launch,current = [p.read_bytes() for p in archives]
launch = launch[:saved["archive_length"]]
assert sha1(launch).digest() in manifest.read_bytes()

def scan(blob):
    count = unpack_from("<I",blob,4)[0]
    cursor = 16
    members = {}
    for _ in range(count):
        offset,size,width = unpack_from("<III",blob,cursor)
        cursor += 12
        name = blob[cursor:cursor+width].decode("utf-8")
        cursor += width
        if name in saved["assets"]:
            assert name not in members
            members[name] = blob[offset:offset+size]
    return members

left,right = scan(launch),scan(current)
assert left == right and len(left)==4
for name, data in left.items():
    assert sha256(data).hexdigest() == saved["assets"][name]["launch_sha256"]
print("PASS: launch archive digest and four raw member comparisons")
