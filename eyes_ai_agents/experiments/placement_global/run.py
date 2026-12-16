from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
import re
from struct import unpack_from

import capstone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROBE = ROOT/"experiments/depot_executable_probe"
SOURCE = ROOT/"experiments/launch_unpack_compare/run.py"
spec = spec_from_file_location("pe_compare",SOURCE)
pe = module_from_spec(spec)
spec.loader.exec_module(pe)


def hit_starts(data,location):
    if data[location-1] == 0xa3:
        yield location-1
    if data[location-2] == 0x89 and data[location-1] & 0xc7 == 5:
        yield location-2
    if data[location-2:location] == b"\xc7\x05":
        yield location-2


def strings(data, ranges, instructions):
    found = set()
    for i in instructions:
        for op in i.operands:
            if op.type != capstone.CS_OP_IMM:
                continue
            target = op.imm
            try:
                at = pe.offset(ranges,target)
            except StopIteration:
                continue
            match = re.match(rb"[ -~]{5,100}\0",data[at:at+101])
            if match:
                found.add(match.group()[:-1].decode("ascii"))
    return sorted(found)


def inspect(data,target):
    ranges = pe.sections(data)
    pointer = target.to_bytes(4,"little")
    decoder = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    decoder.detail = True
    header = unpack_from("<I",data,60)[0]
    count = unpack_from("<H",data,header+6)[0]
    table = header+24+unpack_from("<H",data,header+20)[0]
    sites = []
    occurrences = 0
    for k,(start,size,va) in enumerate(ranges):
        flags = unpack_from("<I",data,table+40*k+36)[0]
        if not flags & 0x20000000:
            continue
        at = data.find(pointer,start,start+size)
        while at != -1:
            occurrences += 1
            for anchor in hit_starts(data,at):
                ins = next(decoder.disasm(data[anchor:anchor+10],va+anchor-start,count=1))
                assert ins.operands[0].mem.disp == target
                prologue = data.rfind(bytes.fromhex("cc558bec"),max(start,anchor-128),anchor)
                lo = prologue+1 if prologue != -1 else anchor
                context = list(decoder.disasm(data[lo:min(start+size,anchor+128)],va+lo-start))
                selected = next((j for j,i in enumerate(context) if i.address==ins.address),None)
                if selected is not None:
                    context = context[max(0,selected-12):selected+15]
                else:
                    context = [ins]
                sites.append(dict(offset=anchor,va=ins.address,bytes=ins.bytes.hex(),
                                  context=[[i.mnemonic,i.op_str] for i in context],
                                  strings=strings(data,ranges,context)))
            at = data.find(pointer,at+1,start+size)
    return dict(target=target,occurrences=occurrences,writes=sites)


def main():
    assert list(hit_starts(bytes.fromhex("9090a378563412"),3))==[2]
    assert list(hit_starts(bytes.fromhex("90890d78563412"),3))==[1]
    assert list(hit_starts(bytes.fromhex("908b0d78563412"),3))==[]
    sources = json.loads((PROBE/"result.json").read_bytes())["files"]
    audit = json.loads((PROBE/"audit.json").read_bytes())
    launch = Path(sources[2]["path"]).read_bytes()[:audit["launch_bytes"]]
    current = Path(sources[0]["path"]).read_bytes()
    assert sha256(launch).hexdigest()==audit["sha256"]
    assert sha256(current).hexdigest()==sources[0]["sha256"]
    corpus = ROOT/"data/corpus.json"
    assert sum(map(len,json.loads(corpus.read_bytes())["full"].values()))==1036
    results = {name:inspect(data,target) for name,data,target in
               (("launch",launch,0xe40d08),("current",current,0x1205004))}
    for name,item in results.items():
        print(name,item["occurrences"],len(item["writes"]))
        for w in item["writes"]:
            print(hex(w["va"]),w["bytes"],w["strings"])
    paths = (SOURCE,PROBE/"audit.json",PROBE/"result.json",corpus,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")


if __name__ == "__main__":
    main()
