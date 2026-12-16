import hashlib,importlib.util,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
spec=importlib.util.spec_from_file_location('small_refs',P.parent/'eye_named_refs/run.py');refs=importlib.util.module_from_spec(spec);spec.loader.exec_module(refs)
sha=lambda b:hashlib.sha256(b).hexdigest()
ROOTS=[0xd1c6a0,0xd1c8a0]
def calls(ins):
    out=[]
    for i in ins:
        b=bytes.fromhex(i['bytes'])
        if b[:1]==b'\xe8' and len(b)==5:out.append({'call_va':i['va'],'call_file_offset':i['file_offset'],'target_va':i['va']+5+int.from_bytes(b[1:],'little',signed=True)})
    return out
def shared(roots,m):
    common=set(x['target_va'] for x in roots[1]['calls']);out=[]
    for x in roots[0]['calls']:
        v=x['target_va'];off=refs.offset(m,v);s=refs.sec(m,off) if off is not None else None
        if v in common and v not in ROOTS and v not in out and s and s['flags']&0x20000000:out.append(v)
    return out
def preflight():
    raw=b'\xe8'+struct.pack('<i',0x1234-0x1000-5)+b'\xc3\xe8'+struct.pack('<i',0x5678-0x1006-5);cs=refs.capstone.Cs(refs.capstone.CS_ARCH_X86,refs.capstone.CS_MODE_32);out=[]
    for i in cs.disasm(raw,0x1000):
        out.append({'va':i.address,'file_offset':i.address-0x1000,'bytes':bytes(i.bytes).hex()})
        if i.mnemonic=='ret':break
    assert calls(out)==[{'call_va':0x1000,'call_file_offset':0,'target_va':0x1234}] and len(out)==2
    m={'base':0,'sections':[{'offset':0x1000,'rva':0x1000,'size':0x1000,'flags':0x20000000}]};roots=[{'calls':[{'target_va':v} for v in [0x1234,0x1234,0x1400,0x1700,0x9000]]},{'calls':[{'target_va':v} for v in [0x1700,0x1234,0x9000]]}];assert shared(roots,m)==[0x1234,0x1700]
    return {'rel32_fixture':raw.hex(),'first_ret_instruction_count':2,'shared_selection':[0x1234,0x1700],'excluded_duplicate_nonshared_outside':3}
def main():
    pf=preflight();source=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe');b=source.read_bytes();assert sha(b)=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd';m=refs.pe(b);cache=P/'cache';cache.mkdir(exist_ok=True)
    def acquire(v,role):
        off=refs.offset(m,v);s=refs.sec(m,off);assert s['flags']&0x20000000;end=min(off+4096,s['offset']+s['size']);path=cache/(hex(v)+'.bin');assert not path.exists();path.write_bytes(b[off:end]);ins=refs.listing(b,off,end,m);decoded_end=ins[-1]['file_offset']+len(bytes.fromhex(ins[-1]['bytes'])) if ins else off;vs={x['va'] for x in ins};branches=[]
        for x in ins:
            if x['mnemonic'].startswith('j') or x['mnemonic'].startswith('loop'):
                for f in x['fields']:
                    if f['kind']=='immediate':branches.append({'from_va':x['va'],'target_va':f['value'],'target_in_listing':f['value'] in vs})
        return {'va':v,'file_offset':off,'role':role,'cache':{'path':'cache/'+path.name,'bytes':end-off,'sha256':sha(path.read_bytes())},'instructions':ins,'calls':calls(ins),'branches':branches,'ends_at_ret':bool(ins and ins[-1]['mnemonic'].startswith('ret')),'decoded_bytes':decoded_end-off,'all_direct_branch_targets_in_listing':all(x['target_in_listing'] for x in branches)}
    roots=[acquire(v,'root') for v in ROOTS];targets=shared(roots,m);functions=roots+[acquire(v,'shared') for v in targets[:8]];strings=[]
    for fun in functions:
        for ins in fun['instructions']:
            for f in ins['fields']:
                loc=refs.offset(m,f['value']);s=refs.sec(m,loc) if loc is not None else None
                if not s or s['name']!='.rdata':continue
                end=b.find(b'\0',loc,min(loc+129,s['offset']+s['size']))
                if end<loc+4:continue
                raw=b[loc:end]
                if all(32<=c<127 for c in raw) and len(strings)<32 and all(x['file_offset']!=loc for x in strings):strings.append({'file_offset':loc,'va':f['value'],'text':raw.decode()})
    out={'status':'COMPLETE_BOUNDED_SAVE_CALLEE_LOOKUP','source_path':str(source),'source_sha256':sha(b),'pe':m,'producer_sha256':sha(Path(__file__).read_bytes()),'helper_sha256':sha((P.parent/'eye_named_refs/run.py').read_bytes()),'protocol_sha256':sha((P/'PROTOCOL.md').read_bytes()),'n147_report_sha256':sha((P.parent/'eye_named_refs/report.json').read_bytes()),'corpus_sha256':sha((ROOT/'data/corpus.json').read_bytes()),'preflight':pf,'shared_targets_all':targets,'shared_targets_uninspected':targets[8:],'functions':functions,'strings':strings}
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n')
    lines=[]
    for fun in functions:
        lines.append('FUNCTION '+hex(fun['va'])+' '+fun['role'])
        for i in fun['instructions']:lines.append(str(i['va'])+' '+i['bytes']+' '+i['mnemonic']+' '+i['operands'])
    (P/'listing.txt').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'shared':[hex(v) for v in targets],'functions':[{k:f[k] for k in ('va','decoded_bytes','ends_at_ret','all_direct_branch_targets_in_listing')} for f in functions],'strings':strings},indent=2))
if __name__=='__main__':main()
