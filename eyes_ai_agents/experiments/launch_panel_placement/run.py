from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
import re
from struct import unpack_from

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROBE = ROOT/"experiments/depot_executable_probe"
PLACEMENT = ROOT/"experiments/eyes_placement/run.py"
COMPARE = ROOT/"experiments/launch_unpack_compare/run.py"


def module(name,path):
    spec = spec_from_file_location(name,path)
    handle = module_from_spec(spec)
    spec.loader.exec_module(handle)
    return handle


def references(data,ranges,target):
    candidates = []
    for start,size,va in ranges:
        for m in re.finditer(b"[\xe8\xe9]",data[start:start+size-4]):
            offset = start + m.start()
            src = va + m.start()
            if src+5+unpack_from("<i",data,offset+1)[0] == target:
                candidates.append((offset,src))
    return candidates


def structure(insns,base):
    pattern = []
    for ins in insns:
        op = ins["operands"]
        if ins["mnemonic"] == "call":
            op = re.sub(r"^0x[0-9a-f]+$","<callee>",op)
        elif ins["mnemonic"].startswith("j") and re.fullmatch(r"0x[0-9a-f]+",op):
            op = str(int(op,16)-base)
        op = re.sub(r"\[(0x[0-9a-f]{6,8})\]","[<absolute>]",op)
        pattern.append((ins["va"]-base,ins["mnemonic"],op))
    return pattern


def main():
    synthetic = bytes.fromhex("90e80500000090")
    assert references(synthetic,[(0,len(synthetic),100)],111) == [(1,101)]
    p = module("placement",PLACEMENT)
    compare = module("comparison",COMPARE)
    prior = json.loads((PLACEMENT.parent/"report.json").read_bytes())
    reference = prior["contexts"][0]
    sources = json.loads((PROBE/"result.json").read_bytes())["files"]
    verified = json.loads((PROBE/"audit.json").read_bytes())
    launch = Path(sources[2]["path"]).read_bytes()[:verified["launch_bytes"]]
    assert sha256(launch).hexdigest() == verified["sha256"]
    corpus = ROOT/"data/corpus.json"
    assert sum(map(len,json.loads(corpus.read_bytes())["full"].values())) == 1036
    anchor = json.loads((PROBE/"extraction.json").read_bytes())["anchor"]
    start = launch.rfind(bytes.fromhex("cc558bec"),anchor-128,anchor)+1
    assert start > 0
    ranges = compare.sections(launch)
    target = compare.address(ranges,start)
    metadata = p.h.h.pe(launch)
    executable = [(s["offset"],s["size"],p.h.h.va(metadata,s["offset"]))
                  for s in metadata["sections"] if s["flags"] & 0x20000000]
    calls = references(launch,executable,target)
    assert len(calls) == 1,calls
    file,va = calls[0]
    begin = launch.rfind(bytes.fromhex("558bec"),file-2048,file)
    assert begin >= file-2048
    base = compare.address(ranges,begin)
    graph = p.h.cfg(launch[begin:file+2048],base)
    old = graph["instructions"]
    new = reference["graph"]["instructions"]
    assert any(i["va"]==va and i["mnemonic"]=="call" for i in old)
    old_pattern = structure(old,base)
    new_pattern = structure(new,reference["start_va"])
    differences = [[a,b] for a,b in zip(old_pattern,new_pattern) if a!=b]
    counts = Counter(i["mnemonic"] for i in old)
    for i in old:
        offset = compare.offset(ranges,i["va"])
        assert launch[offset:offset+len(bytes.fromhex(i["bytes"]))].hex() == i["bytes"]
    data = dict(launch_target=target,launch_call=va,entry=base,
                launch_count=len(old),current_count=len(new),
                differing_forms=differences,call_inventory=calls,
                mnemonic_counts=dict(counts),graph=graph)
    paths = [PLACEMENT,PLACEMENT.parent/"report.json",COMPARE,corpus,
             PROBE/"audit.json",PROBE/"extraction.json",HERE/"PLAN.md",Path(__file__)]
    data["sha256"] = {str(path.relative_to(ROOT)):sha256(path.read_bytes()).hexdigest() for path in paths}
    (HERE/"result.json").write_text(json.dumps(data,indent=2)+"\n")
    print(len(old),len(new),len(differences),hex(base),hex(va))
    print(differences[:16])
    print({k:v for k,v in graph.items() if k!="instructions" and k!="edges"})


if __name__ == "__main__":
    main()
