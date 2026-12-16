import hashlib,json,struct
from pathlib import Path
import capstone
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
ENTRY=0x44d070

def pe(data):
    at=struct.unpack_from('<I',data,60)[0];assert data[at:at+4]==b'PE\0\0'
    assert struct.unpack_from('<H',data,at+24)[0]==0x10b
    base=struct.unpack_from('<I',data,at+24+28)[0];count=struct.unpack_from('<H',data,at+6)[0];table=at+24+struct.unpack_from('<H',data,at+20)[0];sections=[]
    for i in range(count):
        p=table+40*i;virtual_size,rva,size,offset=struct.unpack_from('<4I',data,p+8);flags=struct.unpack_from('<I',data,p+36)[0]
        sections.append(dict(name=data[p:p+8].rstrip(b'\0').decode(),rva=rva,virtual_size=virtual_size,size=size,offset=offset,flags=flags))
    return base,sections

def cfg(data,entry,offset,cs):
    todo=[entry];seen={};unknown=[];calls=[];edges=[]
    while todo and len(seen)<256:
        va=todo.pop()
        if va in seen:continue
        if not entry<=va<entry+4096:unknown.append(dict(kind='outside_bound',va=va));continue
        at=offset(va)
        if at is None:unknown.append(dict(kind='unmapped',va=va));continue
        ins=next(cs.disasm(data[at:at+16],va,count=1),None)
        if ins is None:unknown.append(dict(kind='decode_failed',va=va));continue
        memory=[]
        for op in ins.operands:
            if op.type==capstone.CS_OP_MEM:memory.append(dict(base=op.mem.base,index=op.mem.index,segment=op.mem.segment,displacement=op.mem.disp,size=op.size))
        record=dict(va=va,file_offset=at,bytes=bytes(ins.bytes).hex(),mnemonic=ins.mnemonic,operands=ins.op_str,memory=memory);seen[va]=record
        if ins.group(capstone.CS_GRP_RET) or ins.mnemonic=='int3':continue
        if ins.group(capstone.CS_GRP_CALL):calls.append(dict(va=va,target=ins.operands[0].imm if ins.operands and ins.operands[0].type==capstone.CS_OP_IMM else None))
        if ins.group(capstone.CS_GRP_JUMP):
            if ins.operands and ins.operands[0].type==capstone.CS_OP_IMM:
                target=ins.operands[0].imm;todo.append(target);edges.append([va,target,'branch'])
            else:unknown.append(dict(kind='indirect_jump',va=va))
            if ins.mnemonic=='jmp':continue
        todo.append(va+ins.size);edges.append([va,va+ins.size,'fallthrough'])
    if todo:unknown.append(dict(kind='instruction_cap',pending=sorted(set(todo))))
    return dict(entry=entry,instructions=[seen[k] for k in sorted(seen)],calls=calls,edges=edges,unknown=unknown)

def main():
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True
    fixture=bytes.fromhex('f20f1109c3');listing=cfg(fixture,0,lambda va:va if 0<=va<len(fixture) else None,cs)
    assert [i['mnemonic'] for i in listing['instructions']]==['movsd','ret'] and not listing['unknown']
    branch=cfg(bytes.fromhex('eb029090c3'),0,lambda va:va if 0<=va<5 else None,cs);assert [i['va'] for i in branch['instructions']]==[0,4]
    source=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe');data=source.read_bytes();assert sha(data)=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'
    base,sections=pe(data)
    def offset(va):
        return next((s['offset']+va-base-s['rva'] for s in sections if base+s['rva']<=va<base+s['rva']+s['size']),None)
    assert any(s['flags']&0x20000000 and base+s['rva']<=ENTRY<base+s['rva']+s['size'] for s in sections)
    at=offset(0x61ff45);call=data[at:at+5];assert call[0]==0xe8 and 0x61ff4a+struct.unpack_from('<i',call,1)[0]==ENTRY
    graph=cfg(data,ENTRY,offset,cs);scalars=[];seen=set()
    for ins in graph['instructions']:
        for mem in ins['memory']:
            value=mem['displacement']&0xffffffff;size=8 if ins['mnemonic']=='comisd' else mem['size']
            if mem['base']==mem['index']==mem['segment']==0 and 0<size<=8 and (value,size) not in seen:
                seen.add((value,size));start=offset(value)
                if len(scalars)<16 and start is not None:scalars.append(dict(va=value,file_offset=start,size=size,bytes=data[start:start+size].hex(),float64=struct.unpack_from('<d',data,start)[0] if size==8 else None))
    caller_table=[]
    for va in [0x1054630,0x1054638]:
        start=offset(va);assert start is not None;caller_table.append(dict(va=va,file_offset=start,size=8,bytes=data[start:start+8].hex(),float64=struct.unpack_from('<d',data,start)[0]))
    assert len(scalars)+len(caller_table)<=16
    cp=R/'data/corpus.json';assert sum(map(len,json.loads(cp.read_text())['full'].values()))==1036
    prior=P.parent/'eyes_placement/report.json';result=dict(source=str(source),source_sha256=sha(data),corpus_sha256=sha(cp.read_bytes()),prior_sha256=sha(prior.read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),scalar_amendment_sha256=sha((P/'SCALAR_AMENDMENT.md').read_bytes()),initial_result_sha256=sha((P/'result_initial_operand_metadata.json').read_bytes()),initial_code_sha256=sha((P/'run_initial_operand_metadata.py').read_bytes()),capstone=capstone.__version__,image_base=base,sections=sections,caller=dict(va=0x61ff45,file_offset=at,bytes=call.hex(),target=ENTRY),graph=graph,scalars=scalars,caller_conversion_table=caller_table,absolute_scalar_candidates=len(seen),scalar_read_cap=16,fixtures=[listing,branch])
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    (P/'listing.txt').write_text('\n'.join(f"{i['va']:#x} {i['bytes']} {i['mnemonic']} {i['operands']}" for i in graph['instructions'])+'\n')
    print(json.dumps(dict(instructions=len(graph['instructions']),calls=graph['calls'],unknown=graph['unknown'],scalars=scalars,caller_table=caller_table)))
if __name__=='__main__':main()
