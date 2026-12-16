from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"result.json").read_bytes())
for name,digest in result["sha256"].items():
    assert sha256((root/name).read_bytes()).hexdigest()==digest
placement = root/"experiments/eyes_placement"
current = json.loads((placement/"report.json").read_bytes())["contexts"][0]
raw = json.loads((placement/"data.json").read_bytes())["values"]
probe = root/"experiments/depot_executable_probe"
sources = json.loads((probe/"result.json").read_bytes())["files"]
audit = json.loads((probe/"audit.json").read_bytes())
launch = Path(sources[2]["path"]).read_bytes()[:audit["launch_bytes"]]
assert sha256(launch).hexdigest()==audit["sha256"]
pe = int.from_bytes(launch[60:64],"little")
count = int.from_bytes(launch[pe+6:pe+8],"little")
optional = int.from_bytes(launch[pe+20:pe+22],"little")
image = int.from_bytes(launch[pe+52:pe+56],"little")
sections = [unpack_from("<4I",launch,pe+24+optional+40*i+8) for i in range(count)]

def file_at(va):
    return next(file+va-image-rva for _,rva,size,file in sections
                if image+rva <= va < image+rva+size)

old = {i["va"]-result["entry"]:i for i in result["graph"]["instructions"]}
new = {i["va"]-current["start_va"]:i for i in current["graph"]["instructions"]}
assert old.keys()==new.keys()
for rel, ins in old.items():
    at = file_at(ins["va"])
    payload = bytes.fromhex(ins["bytes"])
    assert launch[at:at+len(payload)]==payload
    assert ins["mnemonic"]==new[rel]["mnemonic"]
    if ins["mnemonic"].startswith("j"):
        assert ins["bytes"]==new[rel]["bytes"]
call = file_at(result["launch_call"])
assert launch[call]==0xe8
assert result["launch_call"]+5+unpack_from("<i",launch,call+1)[0]==result["launch_target"]
for pin in ("35e0c74b0e","81fbe8030000"):
    assert any(i["bytes"]==pin for i in old.values())

values = []
for item in raw:
    needle = f"0x{item['va']:x}"
    matches = [rel for rel,ins in new.items() if needle in ins["operands"]]
    assert matches
    addresses = {int(re.findall(r"0x[0-9a-f]{6,8}",old[rel]["operands"])[-1],16)
                 for rel in matches}
    assert len(addresses)==1
    va = addresses.pop()
    data = bytes.fromhex(item["bytes"])
    at = file_at(va)
    assert launch[at:at+len(data)]==data
    values.append({"launch_va":va,"current_va":item["va"],"bytes":item["bytes"]})
(here/"audit.json").write_text(json.dumps(values,indent=2)+"\n")
print("PASS: 189 instruction byte checks, branch/call pins and six scalar/string operands")
