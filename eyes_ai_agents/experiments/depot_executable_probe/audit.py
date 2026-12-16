from hashlib import sha1, sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
report = json.loads((here/"chunks.json").read_bytes())["2326595580679356504"]
assert report["constructor_covered"]
ranges = report["candidate_matching"]
assert len(ranges) == report["chunks"]
assert ranges[0][0] == 0 and ranges[-1][1] == report["size"]
assert all(left[1] == right[0] for left,right in zip(ranges,ranges[1:]))
files = json.loads((here/"result.json").read_bytes())["files"]
candidate = next(f for f in files if f["pe_time"]=="2020-10-15T15:04:33+00:00")
data = Path(candidate["path"]).read_bytes()
assert sha256(data).hexdigest() == candidate["sha256"]
prefix = data[:report["size"]]
assert sha1(prefix).hexdigest() == report["expected_sha1"]
assert len(data) > len(prefix)
extraction = json.loads((here/"extraction.json").read_bytes())
assert extraction["end"] < len(prefix)
for case in extraction["tables"]:
    for at, slot, value in case["stores"]:
        assert prefix[at:at+3] == bytes((0xc7,0x45,0xb4+4*slot))
        assert int.from_bytes(prefix[at+3:at+7],"little") == value
result = dict(sha1=sha1(prefix).hexdigest(),sha256=sha256(prefix).hexdigest(),
              launch_bytes=len(prefix),trailing_bytes=len(data)-len(prefix))
(here/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
print(result)
