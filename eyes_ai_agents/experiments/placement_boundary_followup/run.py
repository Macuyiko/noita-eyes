import importlib.util
import json
import struct
from hashlib import sha256
from pathlib import Path
import capstone

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/save_buffer_transform/run.py'
spec=importlib.util.spec_from_file_location('bounded_cfg',HELPER);H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
def sha(b):return sha256(b).hexdigest()
def hits(data,pat):
    out=[];at=0
    while (at:=data.find(pat,at))>=0:out.append(at);at+=1
    return out
def main():
    source=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe');data=source.read_bytes()
    assert sha(data)=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'
    pe=H.h.pe(data);refs=[]
    for section in pe['sections']:
        if not section['flags']&0x20000000:continue
        start,end=section['offset'],section['offset']+section['size']
        for off in range(start,end-4):
            if data[off] not in (0xe8,0xe9):continue
            va=H.h.va(pe,off);target=(va+5+struct.unpack_from('<i',data,off+1)[0])&0xffffffff
            if target==0x61fe80:refs.append(dict(file_offset=off,va=va,bytes=data[off:off+5].hex()))
    refs.sort(key=lambda r:r['file_offset']);functions=[];cache=HERE/'cache';cache.mkdir(exist_ok=True)
    requests=[]
    for r in refs[:8]:
        off=r['file_offset'];sec=H.h.sec(pe,off)
        start=data.rfind(bytes.fromhex('558bec'),max(sec['offset'],off-4096),off+1)
        if start<0:functions.append(dict(reference=r,status='NO_PROLOGUE'));continue
        requests.append((f'caller_{off}',start,min(sec['offset']+sec['size'],off+2048),r))
    off=H.h.offset(pe,0x44d070);sec=H.h.sec(pe,off)
    requests.append(('helper_44d070',off,min(off+4096,sec['offset']+sec['size']),None))
    for name,start,end,reference in requests:
        raw=data[start:end];path=cache/(name+'.bin');path.write_bytes(raw);va=H.h.va(pe,start);graph=H.cfg(raw,va)
        functions.append(dict(name=name,file_interval=[start,end],entry_va=va,reference=reference,
                              cache=str(path.relative_to(HERE)),cache_sha256=sha(raw),graph=graph))
    address=struct.pack('<I',0x1205004);allglobal=hits(data,address);contexts=[]
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    executable=[off for off in allglobal if H.h.sec(pe,off) and H.h.sec(pe,off)['flags']&0x20000000]
    for off in executable[:16]:
        sec=H.h.sec(pe,off);start=max(sec['offset'],off-64);end=min(sec['offset']+sec['size'],off+68)
        path=cache/f'global_{off}.bin';raw=data[start:end];path.write_bytes(raw)
        contexts.append(dict(reference_file_offset=off,reference_va=H.h.va(pe,off),file_interval=[start,end],
                             cache=str(path.relative_to(HERE)),cache_sha256=sha(raw),
                             listing=[dict(va=i.address,bytes=bytes(i.bytes).hex(),mnemonic=i.mnemonic,operands=i.op_str)
                                      for i in cs.disasm(raw,H.h.va(pe,start))]))
    out=dict(source=str(source),source_sha256=sha(data),direct_refs=refs,functions=functions,
             pointer_refs={hex(v):hits(data,struct.pack('<I',v)) for v in (0x61fe80,0x61ed60)},
             global_refs=allglobal,global_executable_refs=executable,global_contexts=contexts,
             fixtures=H.preflight(),hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in
                        [HERE/'PLAN.md',Path(__file__),HELPER,ROOT/'experiments/eye_named_refs/run.py',ROOT/'data/corpus.json']})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    listing=[]
    for fun in functions:
        listing.append(json.dumps({k:v for k,v in fun.items() if k!='graph'}))
        for i in fun.get('graph',{}).get('instructions',[]):listing.append(f'{i["va"]:#x} {i["bytes"]} {i.get("mnemonic", "?")} {i.get("operands", "")}')
    for c in contexts:
        listing.append('GLOBAL '+str(c['reference_file_offset']))
        for i in c['listing']:listing.append(f'{i["va"]:#x} {i["bytes"]} {i["mnemonic"]} {i["operands"]}')
    (HERE/'listing.txt').write_text('\n'.join(listing)+'\n')
    print(json.dumps(dict(direct_refs=refs,pointer_counts={k:len(v) for k,v in out['pointer_refs'].items()},
                         global_ref_count=len(allglobal),global_exec_refs=len(executable),
                         functions=[dict(name=f.get('name'),instructions=len(f.get('graph',{}).get('instructions',[])),
                                         outside=f.get('graph',{}).get('outside_edges')) for f in functions])))

if __name__=='__main__':main()
