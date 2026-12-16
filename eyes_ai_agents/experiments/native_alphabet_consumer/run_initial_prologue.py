import hashlib,json,struct
from pathlib import Path
import capstone
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def hits(b,pat):
    result=[];at=b.find(pat)
    while at>=0:result.append(at);at=b.find(pat,at+1)
    return result
def fields(ins):
    result=[]
    for op in ins.operands:
        if op.type==capstone.CS_OP_IMM and ins.imm_size:result.append(dict(kind='immediate',value=op.imm&0xffffffff,offset=ins.imm_offset,size=ins.imm_size))
        if op.type==capstone.CS_OP_MEM and ins.disp_size:result.append(dict(kind='memory_displacement',value=op.mem.disp&0xffffffff,offset=ins.disp_offset,size=ins.disp_size,base=op.mem.base,index=op.mem.index,scale=op.mem.scale))
    return result
def graph(b,base,sections,entry,cs):
    def offset(va):
        for s in sections:
            if s['virtual_address']<=va-base<s['virtual_address']+s['raw_size']:return s['raw_start']+va-base-s['virtual_address']
        return None
    queue=[entry];listing={};unresolved=[]
    while queue and len(listing)<256:
        address=queue.pop()
        if address in listing:continue
        at=offset(address)
        if at is None or not entry<=address<entry+1024:unresolved.append(dict(kind='outside_bound',va=address));continue
        ins=next(cs.disasm(b[at:at+16],address,count=1),None)
        if ins is None:unresolved.append(dict(kind='decode_failed',va=address));continue
        row=dict(va=address,file_offset=at,bytes=bytes(ins.bytes).hex(),mnemonic=ins.mnemonic,operands=ins.op_str,fields=fields(ins));listing[address]=row
        if ins.mnemonic.startswith('ret') or ins.mnemonic=='int3':continue
        if ins.mnemonic.startswith('j'):
            if ins.operands and ins.operands[0].type==capstone.CS_OP_IMM:queue.append(ins.operands[0].imm)
            else:unresolved.append(dict(kind='indirect_jump',va=address))
            if ins.mnemonic=='jmp':continue
        queue.append(address+ins.size)
    if queue:unresolved.append(dict(kind='instruction_cap',pending=sorted(set(queue))))
    return dict(entry=entry,instructions=[listing[k] for k in sorted(listing)],unresolved=unresolved)
def main():
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True;v=0x40abc0;fixture=b'\xba'+struct.pack('<I',v)+b'\x8a\x80'+struct.pack('<I',v)+b'\xc3';rows=list(cs.disasm(fixture,0x401000))
    assert fields(rows[0])[0]['value']==v and fields(rows[0])[0]['offset']==1 and fields(rows[1])[0]['value']==v and fields(rows[1])[0]['offset']==2
    cp=R/'data/corpus.json';c=cp.read_bytes();assert sha(c)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,json.loads(c)['full'].values()))==1036
    prior=P.parent/'native_alphabet_literals/result.json';old=json.loads(prior.read_text());images=[]
    for record in old['records']:
        path=Path(record['path']);b=path.read_bytes();assert sha(b)==record['sha256'];sections=record['sections'];pe=struct.unpack_from('<I',b,60)[0];assert struct.unpack_from('<H',b,pe+24)[0]==0x10b;base=struct.unpack_from('<I',b,pe+24+28)[0]
        def va(off):
            s=next(s for s in sections if s['raw_start']<=off<s['raw_start']+s['raw_size']);return base+s['virtual_address']+off-s['raw_start']
        literal=record['candidates'][0];assert literal['text']=='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789';address=va(literal['offset']);refs=hits(b,struct.pack('<I',address));out=[]
        for ref in refs[:16]:
            section=next((s for s in sections if s['raw_start']<=ref<s['raw_start']+s['raw_size']),None);item=dict(pointer_file_offset=ref,section=section['name'] if section else None)
            if section and section['flags']&0x20000000:
                start=b.rfind(b'\x55\x8b\xec',max(section['raw_start'],ref-512),ref)
                if start>=0:
                    cfg=graph(b,base,sections,va(start),cs);bindings=[]
                    for ins in cfg['instructions']:
                        for f in ins['fields']:
                            if f['value']==address and f['size']==4 and ins['file_offset']+f['offset']==ref:bindings.append(ins['va'])
                    item.update(cfg=cfg,bindings=bindings,status='BOUND_OPERAND' if bindings else 'UNKNOWN_ENTRY_OR_REFERENCE')
                else:item['status']='UNKNOWN_NO_PROLOGUE'
            else:item['status']='UNINSPECTED_DATA_REFERENCE'
            out.append(item)
        images.append(dict(path=str(path),sha256=sha(b),image_base=base,string_va=address,string_file_offset=literal['offset'],all_pointer_offsets=refs,uninspected=max(0,len(refs)-16),references=out))
    result=dict(corpus_sha256=sha(c),prior_sha256=sha(prior.read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),capstone=capstone.__version__,images=images)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([dict(path=x['path'],va=hex(x['string_va']),references=[dict(offset=y['pointer_file_offset'],status=y['status'],bindings=y.get('bindings'),instructions=len(y.get('cfg',{}).get('instructions',[]))) for y in x['references']],uninspected=x['uninspected']) for x in images]))
if __name__=='__main__':main()
