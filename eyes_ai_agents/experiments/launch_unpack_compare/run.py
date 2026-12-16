from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from

import capstone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROBE = ROOT/"experiments/depot_executable_probe"
CURRENT = ROOT/"experiments/installed_binary/disassembly.json"
CORPUS = ROOT/"data/corpus.json"


def sections(data):
    pe = unpack_from("<I",data,60)[0]
    assert data[pe:pe+4] == b"PE\0\0"
    count = unpack_from("<H",data,pe+6)[0]
    opt = unpack_from("<H",data,pe+20)[0]
    base = unpack_from("<I",data,pe+24+28)[0]
    start = pe+24+opt
    result = []
    for i in range(count):
        a = start+40*i
        _,rva,size,offset = unpack_from("<4I",data,a+8)
        result.append((offset,size,base+rva))
    return result


def address(sections, offset):
    return next(va+offset-at for at,n,va in sections if at<=offset<at+n)


def offset(sections, va):
    return next(at+va-start for at,n,start in sections if start<=va<start+n)


def disassemble(data, start, limit, va):
    cs = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    cs.detail = True
    listing = []
    for i in cs.disasm(data[start:start+limit],va):
        listing.append(i)
        if i.mnemonic.startswith("ret"):
            return listing
    raise ValueError("No bounded return")


def normalized(instruction, ranges):
    data = bytearray(instruction.bytes)
    encoding = instruction.encoding
    if instruction.mnemonic == "call" and encoding.imm_size == 4:
        a = encoding.imm_offset
        data[a:a+4] = b"\x00"*4
    if encoding.disp_size == 4 and any(
        op.type == capstone.CS_OP_MEM and op.mem.base == 0 and op.mem.index == 0
        and any(va<=op.mem.disp<va+n for _,n,va in ranges)
        for op in instruction.operands
    ):
        a = encoding.disp_offset
        data[a:a+4] = b"\x00"*4
    return bytes(data)


def main():
    probe = json.loads((PROBE/"result.json").read_bytes())
    launch_info = json.loads((PROBE/"audit.json").read_bytes())
    data = Path(probe["files"][2]["path"]).read_bytes()[:launch_info["launch_bytes"]]
    current = Path(probe["files"][0]["path"]).read_bytes()
    assert sha256(data).hexdigest() == launch_info["sha256"]
    assert sha256(current).hexdigest() == probe["files"][0]["sha256"]
    assert sum(map(len,json.loads(CORPUS.read_bytes())["full"].values())) == 1036
    anchor = json.loads((PROBE/"extraction.json").read_bytes())["anchor"]
    prologues = [a for a in range(anchor-128,anchor)
                 if data[a-1:a+3] == b"\xcc\x55\x8b\xec"]
    assert len(prologues) == 1
    launch_start = prologues[0]
    current_start = json.loads(CURRENT.read_bytes())["disassembly_start_file_offset"]
    launch_sections, current_sections = sections(data), sections(current)
    left = disassemble(data,launch_start,8192,address(launch_sections,launch_start))
    right = disassemble(current,current_start,8192,address(current_sections,current_start))
    assert len(left) == len(right)
    assert all(len(a.bytes)==len(b.bytes) and a.mnemonic==b.mnemonic for a,b in zip(left,right))
    damaged = bytearray(data)
    damaged[anchor] ^= 1
    mutant = disassemble(damaged,launch_start,8192,left[0].address)
    assert sum(normalized(a,launch_sections)!=normalized(b,launch_sections)
               for a,b in zip(left,mutant)) == 1
    changed = []
    difference = []
    divisors = []
    for index,(a,b) in enumerate(zip(left,right)):
        if a.bytes != b.bytes:
            changed.append(index)
        if normalized(a,launch_sections) != normalized(b,current_sections):
            difference.append(dict(index=index, launch=f"{a.mnemonic} {a.op_str}",
                                   current=f"{b.mnemonic} {b.op_str}"))
        if b.mnemonic == "call" and b.operands[0].imm == 0xdfdc80:
            assert a.mnemonic == "call"
            divisors.append((a.operands[0].imm,b.operands[0].imm))
    assert len(divisors) == 2 and len(set(divisors)) == 1
    a,b = divisors[0]
    helpers = [disassemble(blob,offset(sec,va),512,va)
               for blob,sec,va in ((data,launch_sections,a),(current,current_sections,b))]
    helper_bytes = [b"".join(i.bytes for i in h) for h in helpers]
    payload = dict(instructions=len(left),changed=len(changed),differences=difference,
                   divide_targets=[a,b],helper_first_return_equal=helper_bytes[0]==helper_bytes[1],
                   helper_first_return_bytes=[len(x) for x in helper_bytes],
                   capstone=capstone.__version__)
    files = [PROBE/"result.json",PROBE/"audit.json",PROBE/"extraction.json",CURRENT,CORPUS,
             HERE/"PLAN.md",Path(__file__)]
    payload["sha256"] = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in files}
    (HERE/"result.json").write_text(json.dumps(payload,indent=2)+"\n")
    print({k:v for k,v in payload.items() if k!="sha256"})


if __name__ == "__main__":
    main()
