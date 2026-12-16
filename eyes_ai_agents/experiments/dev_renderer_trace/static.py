import re,struct
import capstone
def pe(data):
    assert data[:2]==b'MZ';at=struct.unpack_from('<I',data,60)[0];assert data[at:at+4]==b'PE\0\0';machine,count,stamp,_,_,optional,_=struct.unpack_from('<HHIIIHH',data,at+4);opt=at+24;assert machine==332 and struct.unpack_from('<H',data,opt)[0]==0x10b
    base=struct.unpack_from('<I',data,opt+28)[0];size=struct.unpack_from('<I',data,opt+56)[0];sections=[]
    for i in range(count):
        p=opt+optional+40*i;name=data[p:p+8].rstrip(b'\0').decode('ascii');virtual,rva,length,offset=struct.unpack_from('<4I',data,p+8);flags=struct.unpack_from('<I',data,p+36)[0];assert offset+length<=len(data);sections.append(dict(name=name,rva=rva,file_offset=offset,size=length,virtual_size=virtual,flags=flags))
    return dict(image_base=base,image_size=size,coff_timestamp=stamp,sections=sections)
def va_to_file(metadata,va):
    rva=va-metadata['image_base']
    for s in metadata['sections']:
        if s['rva']<=rva<s['rva']+s['size']:return s['file_offset']+rva-s['rva']
    return None
def file_to_va(metadata,offset):
    for s in metadata['sections']:
        if s['file_offset']<=offset<s['file_offset']+s['size']:return metadata['image_base']+s['rva']+offset-s['file_offset']
    return None
def fingerprint(code,va,base,size):
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True;chunks=[];masks=[];instructions=[];masked=[]
    for i in cs.disasm(code,va):
        before=sum(map(len,chunks));b=bytes(i.bytes);mask=bytearray(b'\xff'*len(b));fields=[]
        relative=bool(i.group(capstone.CS_GRP_JUMP) or i.group(capstone.CS_GRP_CALL))
        for op in i.operands:
            if op.type==capstone.CS_OP_IMM and i.imm_size:
                kind='relative_branch' if relative else 'image_immediate'
                if relative or base<=op.imm<base+size:fields.append(dict(offset=i.imm_offset,size=i.imm_size,kind=kind,value=op.imm))
            if op.type==capstone.CS_OP_MEM and op.mem.base==0 and op.mem.index==0 and base<=op.mem.disp<base+size and i.disp_size:fields.append(dict(offset=i.disp_offset,size=i.disp_size,kind='image_memory',value=op.mem.disp))
        for f in fields:
            assert 0<=f['offset']<len(b) and f['offset']+f['size']<=len(b)
            mask[f['offset']:f['offset']+f['size']]=b'\0'*f['size'];masked.append(dict(f,fingerprint_offset=before+f['offset'],instruction_va=i.address,instruction_size=len(b)))
        chunks.append(b);masks.append(bytes(mask));instructions.append(dict(va=i.address,bytes=b.hex(),mnemonic=i.mnemonic,op_str=i.op_str,fields=fields))
        if sum(map(len,chunks))>=96 or i.mnemonic.startswith('ret'):break
    raw=b''.join(chunks);mask=b''.join(masks);assert raw and len(raw)<=256
    return dict(bytes=raw.hex(),mask=mask.hex(),length=len(raw),concrete_bytes=sum(bool(v) for v in mask),fields=masked,instructions=instructions)
def matches(data,metadata,fp):
    raw=bytes.fromhex(fp['bytes']);mask=bytes.fromhex(fp['mask']);pattern=b''.join(re.escape(bytes([v])) if m else b'.' for v,m in zip(raw,mask));out=[];truncated=False
    for s in metadata['sections']:
        if s['name']!='.text' or not(s['flags']&0x20000000):continue
        blob=data[s['file_offset']:s['file_offset']+s['size']]
        for m in re.finditer(b'(?=('+pattern+b'))',blob,re.DOTALL):
            if len(out)==64:truncated=True;break
            offset=s['file_offset']+m.start();out.append(dict(file_offset=offset,va=file_to_va(metadata,offset)))
        if truncated:break
    return out,truncated
def relative_refs(data,metadata,target):
    found=[]
    for s in metadata['sections']:
        if s['name']!='.text' or not(s['flags']&0x20000000):continue
        for i in range(s['file_offset'],s['file_offset']+s['size']-4):
            if data[i] not in [0xe8,0xe9]:continue
            va=file_to_va(metadata,i);destination=va+5+int.from_bytes(data[i+1:i+5],'little',signed=True)
            if destination==target:found.append(dict(file_offset=i,va=va,opcode=data[i],target_va=destination))
    return sorted(found,key=lambda v:v['file_offset'])
