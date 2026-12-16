import importlib.util
import json
import struct
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('pe_only',ROOT/'experiments/eye_named_refs/run.py');H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
def main():
    old=json.loads((HERE/'result.json').read_bytes());source=Path(old['source']);data=source.read_bytes();assert sha(source)==old['source_sha256']
    pe=H.pe(data);out=[]
    for va in (0x1053d98,0x1053968):
        off=H.offset(pe,va);raw=data[off:off+8]
        out.append(dict(va=hex(va),file_offset=off,bytes=raw.hex(),double=struct.unpack('<d',raw)[0]))
    for va in (0x1037230,0xfeb0a8,0xf08870,0x1012280,0x1009de4):
        off=H.offset(pe,va);end=data.find(b'\0',off,off+128);raw=data[off:end] if end>=0 else data[off:off+128]
        out.append(dict(va=hex(va),file_offset=off,bytes=raw.hex(),ascii=raw.decode('ascii',errors='replace'),terminated=end>=0))
    result=dict(values=out,source_sha256=sha(source),addendum_sha256=sha(HERE/'DATA_ADDENDUM.md'),script_sha256=sha(Path(__file__)))
    (HERE/'data.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
