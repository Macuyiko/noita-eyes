import hashlib,importlib.util,json,struct
from pathlib import Path
import capstone
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def hits(b,pat):
    out=[];at=b.find(pat)
    while at>=0:out.append(at);at=b.find(pat,at+1)
    return out
def graph(b,base,sections,entry,cs):
    def offset(va):
        for s in sections:
            if s['virtual_address']<=va-base<s['virtual_address']+s['raw_size']:return s['raw_start']+va-base-s['virtual_address']
        return None
    def string(va):
        at=offset(va)
        if at is None:return None
        end=b.find(b'\0',at,min(len(b),at+161))
        if end<0 or end-at<3 or any(x<32 or x>126 for x in b[at:end]):return None
        return b[at:end].decode('ascii')
    todo=[entry];listing={};unresolved=[]
    while todo and len(listing)<1024:
        address=todo.pop()
        if address in listing:continue
        at=offset(address)
        if at is None or not entry<=address<entry+4096:unresolved.append(dict(kind='outside_bound',va=address));continue
        ins=next(cs.disasm(b[at:at+16],address,count=1),None)
        if ins is None:unresolved.append(dict(kind='decode_failed',va=address));continue
        fields=[]
        for op in ins.operands:
            if op.type==capstone.CS_OP_IMM and ins.imm_size:fields.append(dict(kind='immediate',value=op.imm&0xffffffff,offset=ins.imm_offset,size=ins.imm_size))
            if op.type==capstone.CS_OP_MEM and ins.disp_size:fields.append(dict(kind='memory_displacement',value=op.mem.disp&0xffffffff,offset=ins.disp_offset,size=ins.disp_size))
        literals=[dict(value=f['value'],text=string(f['value'])) for f in fields if string(f['value']) is not None]
        listing[address]=dict(va=address,file_offset=at,bytes=bytes(ins.bytes).hex(),mnemonic=ins.mnemonic,operands=ins.op_str,fields=fields,literals=literals)
        if ins.mnemonic.startswith('ret') or ins.mnemonic=='int3':continue
        if ins.mnemonic.startswith('j'):
            if ins.operands and ins.operands[0].type==capstone.CS_OP_IMM:todo.append(ins.operands[0].imm)
            else:unresolved.append(dict(kind='indirect_jump',va=address))
            if ins.mnemonic=='jmp':continue
        todo.append(address+ins.size)
    if todo:unresolved.append(dict(kind='instruction_cap',pending=sorted(set(todo))))
    return dict(entry=entry,instructions=[listing[k] for k in sorted(listing)],unresolved=unresolved)
def main():
    rp=P/'result.json';original=json.loads(rp.read_text());prior=P.parent/'native_alphabet_literals/result.json';old=json.loads(prior.read_text());cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True;images=[]
    for image,record in zip(original['images'],old['records']):
        path=Path(image['path']);b=path.read_bytes();assert sha(b)==image['sha256'];sections=record['sections'];base=image['image_base']
        def va(off):
            s=next(s for s in sections if s['raw_start']<=off<s['raw_start']+s['raw_size']);return base+s['virtual_address']+off-s['raw_start']
        def executable(value):return any(s['flags']&0x20000000 and base+s['virtual_address']<=value<base+s['virtual_address']+s['raw_size'] for s in sections)
        names=hits(b,b'GuiTextInput\0');refs=[];pairs=[]
        for at in names:
            value=va(at);pointers=hits(b,struct.pack('<I',value));refs.append(dict(name_offset=at,name_va=value,pointers=pointers,uninspected=max(0,len(pointers)-16)))
            for pointer in pointers[:16]:
                for start in range(max(0,pointer-6),pointer+1):
                    if b[start:start+1]!=b'\x68' or b[start+5:start+6]!=b'\x68':continue
                    a,c=struct.unpack_from('<I',b,start+1)[0],struct.unpack_from('<I',b,start+6)[0]
                    fn=c if a==value and pointer==start+1 else a if c==value and pointer==start+6 else None
                    if fn is not None and executable(fn) and (start,fn) not in pairs:pairs.append((start,fn))
        candidates=[]
        for pair,entry in pairs:
            cfg=graph(b,base,sections,entry,cs);bindings=[]
            for ins in cfg['instructions']:
                for field in ins['fields']:
                    if field['value']==image['string_va'] and field['size']==4 and ins['file_offset']+field['offset'] in image['all_pointer_offsets']:bindings.append(dict(instruction_va=ins['va'],pointer_file_offset=ins['file_offset']+field['offset']))
            candidates.append(dict(pair_file_offset=pair,callback=entry,cfg=cfg,alphabet_bindings=bindings))
        images.append(dict(path=image['path'],sha256=image['sha256'],name_references=refs,candidates=candidates))
    doc=Path('D:/SteamLibrary/steamapps/common/Noita/tools_modding/lua_api_documentation.txt');lines=doc.read_text(encoding='utf-8-sig').splitlines();excerpt=[dict(line=i+1,text=line) for i,line in enumerate(lines) if line.startswith('GuiTextInput(')]
    result=dict(initial_result_sha256=sha(rp.read_bytes()),prior_sha256=sha(prior.read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),protocol_sha256=sha((P/'API_ANCHOR_PLAN.md').read_bytes()),documentation=dict(path=str(doc),sha256=sha(doc.read_bytes()),excerpt=excerpt),images=images)
    (P/'api_result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([dict(path=x['path'],names=x['name_references'],candidates=[dict(callback=hex(y['callback']),bindings=y['alphabet_bindings'],instructions=len(y['cfg']['instructions']),unresolved=y['cfg']['unresolved']) for y in x['candidates']]) for x in images]))
if __name__=='__main__':main()
