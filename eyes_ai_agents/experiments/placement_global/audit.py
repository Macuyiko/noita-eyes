from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
for rel,digest in saved["hashes"].items():
    assert sha256((root/rel).read_bytes()).hexdigest()==digest
probe = root/"experiments/depot_executable_probe"
files = json.loads((probe/"result.json").read_bytes())["files"]
launch_size = json.loads((probe/"audit.json").read_bytes())["launch_bytes"]
for name in ("launch","current"):
    blob = Path(files[2 if name=="launch" else 0]["path"]).read_bytes()
    if name=="launch":
        blob = blob[:launch_size]
    record = saved["results"][name]
    pointer = record["target"].to_bytes(4,"little")
    sites = [entry for entry in record["writes"] if entry["strings"]==["new worldseed gen: "]]
    assert len(sites)==1
    at = sites[0]["offset"]
    assert blob[at:at+5] == b"\xa3"+pointer
    assert blob[at+5]==0x68 and blob[at+10:at+12]==b"\x51\x68"
    assert blob[at+12:at+16]==pointer and blob[at+16]==0x68
    string_va = int.from_bytes(blob[at+17:at+21],"little")
    assert blob[at+21]==0xb9 and blob[at+26]==0xe8
    header = unpack_from("<I",blob,60)[0]
    start = header+24+unpack_from("<H",blob,header+20)[0]
    image = unpack_from("<I",blob,header+52)[0]
    sections = [unpack_from("<4I",blob,start+40*k+8)
                for k in range(unpack_from("<H",blob,header+6)[0])]
    pos = next(file+string_va-image-rva for _,rva,size,file in sections
               if image+rva <= string_va < image+rva+size)
    marker = b"new worldseed gen: \x00"
    assert blob[pos:pos+len(marker)]==marker
    caller = (root/"experiments/launch_panel_placement/result.json" if name=="launch" else
              root/"experiments/eyes_placement/report.json")
    graph = json.loads(caller.read_bytes())
    if name=="current":
        graph = graph["contexts"][0]
    assert any(bytes.fromhex(i["bytes"])==b"\xa1"+pointer for i in graph["graph"]["instructions"])
print("PASS: both placement reads and contiguous worldseed write/log operands")
