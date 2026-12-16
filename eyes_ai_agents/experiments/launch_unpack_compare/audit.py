from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from

here = Path(__file__).resolve().parent
root = here.parents[1]
out = json.loads((here/"result.json").read_bytes())
for rel,digest in out["sha256"].items():
    assert sha256((root/rel).read_bytes()).hexdigest() == digest
probe = root/"experiments/depot_executable_probe"
files = json.loads((probe/"result.json").read_bytes())["files"]
launch_size = json.loads((probe/"audit.json").read_bytes())["launch_bytes"]
old = Path(files[2]["path"]).read_bytes()[:launch_size]
new = Path(files[0]["path"]).read_bytes()
dis = json.loads((root/"experiments/installed_binary/disassembly.json").read_bytes())
anchor = json.loads((probe/"extraction.json").read_bytes())["anchor"]
start = old.rfind(bytes.fromhex("cc558bec"),anchor-128,anchor)+1
assert start > 0
new_start = dis["disassembly_start_file_offset"]
diff = Counter()
pairs = defaultdict(set)
for j,ins in enumerate(dis["instructions"]):
    file = ins["file_offset"]
    at = start+file-new_start
    expected = bytes.fromhex(ins["bytes"])
    assert new[file:file+len(expected)] == expected
    launch = old[at:at+len(expected)]
    if launch != expected:
        diff[ins["mnemonic"]] += 1
        if ins["mnemonic"] == "call":
            if expected[:2] == b"\xff\x15":
                assert launch[:2] == expected[:2] and len(launch) == 6
                diff["indirect"] += 1
                continue
            assert launch[0] == expected[0] == 0xe8 and len(launch) == 5
            old_target = at+5+unpack_from("<i",launch,1)[0]
            new_target = file+5+unpack_from("<i",expected,1)[0]
            pairs[new_target].add(old_target)
        else:
            assert j in (3,7,922,984)
            assert launch[:-4] == expected[:-4]
assert diff["call"] == 149 and diff["mov"] == 3 and diff["push"] == 1
print(dict(diff), "direct target pairs", len(pairs))
assert all(len(targets)==1 for targets in pairs.values())
assert len({next(iter(targets)) for targets in pairs.values()}) == len(pairs)
print("PASS: raw differences, one-to-one call targets and 4 address operands")
