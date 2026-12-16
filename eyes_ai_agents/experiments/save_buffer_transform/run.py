import hashlib,heapq,importlib.util,json
from pathlib import Path
import capstone
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('small_pe',P.parent/'eye_named_refs/run.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
ROOTS=[0x809be0,0x576780]
def cfg(raw,base):
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True;todo=[base];seen={};outside=[]
    while todo and len(seen)<4096:
        at=heapq.heappop(todo)
        if at in seen:continue
        if not base<=at<base+len(raw):outside.append(at);continue
        i=next(cs.disasm(raw[at-base:at-base+15],at,count=1),None)
        if i is None:seen[at]={'va':at,'bytes':raw[at-base:at-base+1].hex(),'kind':'UNDECODABLE','edges':[],'fields':[]};continue
        fields=[]
        for op in i.operands:
            if op.type==capstone.CS_OP_IMM and i.imm_size:fields.append({'kind':'immediate','value':op.imm,'offset':i.imm_offset,'size':i.imm_size})
            elif op.type==capstone.CS_OP_MEM and not op.mem.base and not op.mem.index and i.disp_size:fields.append({'kind':'absolute_memory','value':op.mem.disp,'offset':i.disp_offset,'size':i.disp_size})
        kind='NORMAL';edges=[at+i.size];call=None
        if i.group(capstone.CS_GRP_RET):kind='RETURN';edges=[]
        elif i.group(capstone.CS_GRP_JUMP):
            target=next((o.imm for o in i.operands if o.type==capstone.CS_OP_IMM),None)
            if target is None:kind='INDIRECT_JUMP';edges=[]
            else:kind='JUMP' if i.mnemonic=='jmp' else 'CONDITIONAL';edges=[target]+([] if kind=='JUMP' else [at+i.size])
        elif i.group(capstone.CS_GRP_CALL):
            call=next((o.imm for o in i.operands if o.type==capstone.CS_OP_IMM),None);kind='DIRECT_CALL' if call is not None else 'INDIRECT_CALL'
        elif i.mnemonic in ('int3','ud2','hlt'):kind='TRAP';edges=[]
        seen[at]={'va':at,'bytes':bytes(i.bytes).hex(),'mnemonic':i.mnemonic,'operands':i.op_str,'fields':fields,'kind':kind,'edges':edges,'call_target':call}
        for e in edges:
            if e not in seen:heapq.heappush(todo,e)
    return {'instructions':[seen[k] for k in sorted(seen)],'outside_edges':sorted(set(outside)),'pending_cap':sorted(set(todo)),'unknown_instructions':[v for v in sorted(seen) if seen[v]['kind'] in ('INDIRECT_JUMP','UNDECODABLE')]}
def preflight():
    cases=[('branch_over_return','eb01c390c3',[0x1000,0x1003,0x1004],[]),('two_returns','7401c3c3',[0x1000,0x1002,0x1003],[]),('prefixed_return','f3c390c3',[0x1000],[]),('backward','90ebfd',[0x1000,0x1001],[]),('outside','eb7f',[0x1000],[0x1081]),('indirect','ffe0',[0x1000],[])]
    out=[]
    for name,code,starts,external in cases:
        g=cfg(bytes.fromhex(code),0x1000);assert [i['va'] for i in g['instructions']]==starts and g['outside_edges']==external and not g['pending_cap'];out.append({'name':name,'code':code,'graph':g})
    return out
def main():
    pf=preflight();source=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe');b=source.read_bytes();assert sha(b)=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd';m=h.pe(b);(P/'cache').mkdir(exist_ok=True);queue=[{'va':v,'depth':0,'parent':None} for v in ROOTS];seen=set();functions=[];uninspected=[]
    while queue:
        item=queue.pop(0);v=item['va']
        if v in seen:continue
        seen.add(v);off=h.offset(m,v);s=h.sec(m,off) if off is not None else None
        if not s or not s['flags']&0x20000000:uninspected.append(dict(item,reason='NONEXECUTABLE'));continue
        if len(functions)>=10 or item['depth']>2:uninspected.append(dict(item,reason='FUNCTION_CAP' if len(functions)>=10 else 'DEPTH_CAP'));continue
        end=min(off+4096,s['offset']+s['size']);raw=b[off:end];path=P/'cache'/(hex(v)+'.bin');assert not path.exists();path.write_bytes(raw);g=cfg(raw,v)
        for i in g['instructions']:i['file_offset']=h.offset(m,i['va'])
        functions.append(dict(item,file_offset=off,cache={'path':'cache/'+path.name,'bytes':len(raw),'sha256':sha(raw)},graph=g))
        for i in g['instructions']:
            if i['kind']=='DIRECT_CALL':queue.append({'va':i['call_target'],'depth':item['depth']+1,'parent':v})
    strings=[]
    for fun in functions:
        for i in fun['graph']['instructions']:
            for f in i['fields']:
                off=h.offset(m,f['value']);s=h.sec(m,off) if off is not None else None
                if not s or s['name']!='.rdata':continue
                end=b.find(b'\0',off,min(off+129,s['offset']+s['size']))
                if end<off+4:continue
                raw=b[off:end]
                if all(32<=c<127 for c in raw) and len(strings)<32 and all(x['file_offset']!=off for x in strings):strings.append({'file_offset':off,'va':f['value'],'text':raw.decode()})
    out={'status':'COMPLETE_BOUNDED_BUFFER_TRANSFORM_CFG','source_path':str(source),'source_sha256':sha(b),'pe':m,'protocol_sha256':sha((P/'PROTOCOL.md').read_bytes()),'producer_sha256':sha(Path(__file__).read_bytes()),'helper_sha256':sha((P.parent/'eye_named_refs/run.py').read_bytes()),'n148_corrected_sha256':sha((P.parent/'save_named_flow/report_corrected.json').read_bytes()),'corpus_sha256':sha((ROOT/'data/corpus.json').read_bytes()),'preflight':pf,'functions':functions,'uninspected':uninspected,'strings':strings}
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n');lines=[]
    for f in functions:
        lines.append('FUNCTION '+hex(f['va'])+' DEPTH '+str(f['depth']))
        lines.extend(hex(i['va'])+' '+i['bytes']+' '+i.get('mnemonic','?')+' '+i.get('operands','') for i in f['graph']['instructions'])
    (P/'listing.txt').write_text('\n'.join(lines)+'\n');print(json.dumps({'functions':[{'va':hex(f['va']),'depth':f['depth'],'instructions':len(f['graph']['instructions']),'outside':f['graph']['outside_edges'],'unknown':f['graph']['unknown_instructions']} for f in functions],'uninspected':uninspected,'strings':strings},indent=2))
if __name__=='__main__':main()
