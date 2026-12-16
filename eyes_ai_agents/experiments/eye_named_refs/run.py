import hashlib,json,struct,importlib.metadata
from pathlib import Path
import capstone
P=Path(__file__).resolve().parent;ROOT=P.parents[1];NAMES=['ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing']
EXPECTED=['808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd','d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285']
sha=lambda b:hashlib.sha256(b).hexdigest()
def pe(b):
    assert b[:2]==b'MZ';e=struct.unpack_from('<I',b,60)[0];assert b[e:e+4]==b'PE\0\0';n=struct.unpack_from('<H',b,e+6)[0];size=struct.unpack_from('<H',b,e+20)[0];o=e+24;assert struct.unpack_from('<H',b,o)[0]==267;base=struct.unpack_from('<I',b,o+28)[0];sections=[]
    for i in range(n):
        q=o+size+40*i;vs,rva,sz,off=struct.unpack_from('<4I',b,q+8);flags=struct.unpack_from('<I',b,q+36)[0];assert off+sz<=len(b);sections.append(dict(name=b[q:q+8].rstrip(b'\0').decode(),rva=rva,size=sz,offset=off,flags=flags))
    return {'base':base,'sections':sections}
def sec(m,off):return next((s for s in m['sections'] if s['offset']<=off<s['offset']+s['size']),None)
def va(m,off):
    s=sec(m,off);return None if s is None else m['base']+s['rva']+off-s['offset']
def offset(m,v):
    for s in m['sections']:
        if s['rva']<=v-m['base']<s['rva']+s['size']:return s['offset']+v-m['base']-s['rva']
def hits(b,pat):
    out=[];at=0
    while (at:=b.find(pat,at))>=0:out.append(at);at+=1
    return out
def push_pairs(b,start,nameva,m):
    result=[]
    for i in range(max(0,start-6),min(len(b)-9,start+1)):
        if b[i]!=104 or b[i+5]!=104:continue
        a=int.from_bytes(b[i+1:i+5],'little');c=int.from_bytes(b[i+6:i+10],'little')
        if a==nameva and start==i+1:v=c
        elif c==nameva and start==i+6:v=a
        else:continue
        off=offset(m,v);s=sec(m,off) if off is not None else None
        if s and s['flags']&0x20000000:result.append(dict(pair_file_offset=i,function_va=v,function_file_offset=off))
    return result
def listing(b,off,end,m):
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True;out=[]
    for i in cs.disasm(b[off:end],va(m,off)):
        fields=[]
        for op in i.operands:
            if op.type==capstone.CS_OP_IMM and i.imm_size:fields.append(dict(kind='immediate',value=op.imm,offset=i.imm_offset,size=i.imm_size))
            elif op.type==capstone.CS_OP_MEM and not op.mem.base and not op.mem.index and i.disp_size:fields.append(dict(kind='absolute_memory',value=op.mem.disp,offset=i.disp_offset,size=i.disp_size))
        out.append(dict(va=i.address,file_offset=offset(m,i.address),bytes=bytes(i.bytes).hex(),mnemonic=i.mnemonic,operands=i.op_str,fields=fields))
        if i.mnemonic.startswith('ret'):break
    return out
def cache(label,b):
    path=P/'cache'/label;path.parent.mkdir(exist_ok=True);assert not path.exists();path.write_bytes(b);return {'path':'cache/'+label,'bytes':len(b),'sha256':sha(b)}
def fixture():
    b=bytearray(2048);b[:2]=b'MZ';struct.pack_into('<I',b,60,128);b[128:132]=b'PE\0\0';struct.pack_into('<HH',b,132,332,2);struct.pack_into('<H',b,148,224);struct.pack_into('<H',b,152,267);struct.pack_into('<I',b,180,0x400000)
    for i,(name,rva,off,flags) in enumerate([(b'.text',4096,512,0x60000020),(b'.rdata',8192,1024,0x40000040)]):
        q=376+i*40;b[q:q+len(name)]=name;struct.pack_into('<4I',b,q+8,512,rva,512,off);struct.pack_into('<I',b,q+36,flags)
    name=0x402000;fun=0x401040;b[1024:1024+len(NAMES[0])+1]=NAMES[0].encode()+b'\0';b[512:522]=b'\x68'+struct.pack('<I',name)+b'\x68'+struct.pack('<I',fun);b[540:550]=b'\x68'+struct.pack('<I',fun)+b'\x68'+struct.pack('<I',name);m=pe(b)
    assert va(m,1024)==name and offset(m,name)==1024 and offset(m,fun)==576 and len(hits(b,NAMES[0].encode()+b'\0'))==1
    assert push_pairs(b,513,name,m)[0]['function_va']==fun and push_pairs(b,546,name,m)[0]['function_va']==fun
    bad=bytearray(b);bad[517]=0x90;assert not push_pairs(bad,513,name,m);assert not push_pairs(b,513,name+1,m)
    # A data-section pointer is not an executable function candidate.
    bad=bytearray(b);struct.pack_into('<I',bad,518,name);assert not push_pairs(bad,513,name,m)
    return {'positive_orientations':2,'negative_cases':3,'mapping_cases':3,'source_sha256':sha(b)}
def main():
    out={'preflight':fixture(),'protocol_sha256':sha((P/'PROTOCOL.md').read_bytes()),'producer_sha256':sha(Path(__file__).read_bytes()),'corpus_sha256':sha((ROOT/'data/corpus.json').read_bytes()),'capstone_package':importlib.metadata.version('capstone'),'capstone_binding':capstone.__version__,'images':[]}
    for j,filename in enumerate(['noita.exe','noita_dev.exe']):
        path=Path('D:/SteamLibrary/steamapps/common/Noita')/filename;b=path.read_bytes();assert sha(b)==EXPECTED[j];m=pe(b);image={'path':str(path),'sha256':sha(b),'bytes':len(b),'pe':m,'names':[],'function_candidates':[],'nearby_strings':[]};candidates=[]
        for name in NAMES:
            nh=[]
            for at in hits(b,name.encode()+b'\0'):
                v=va(m,at);refs=hits(b,struct.pack('<I',v));record={'string_file_offset':at,'string_va':v,'pointer_count':len(refs),'truncated':len(refs)>16,'references':[]}
                for k,p in enumerate(refs[:16]):
                    s=sec(m,p);r={'pointer_file_offset':p,'pointer_va':va(m,p)}
                    if s is None:r['classification']='UNKNOWN_OUTSIDE_SECTIONS';record['references'].append(r);continue
                    lo=max(s['offset'],p-256);hi=min(s['offset']+s['size'],p+256);r['window_start']=lo;r['cache']=cache(f'{j}_{name}_{at}_{k}.bin',b[lo:hi]);pro=b.rfind(b'\x55\x8b\xec',lo,p)
                    r['prologue_file_offset']=pro if pro>=0 else None;r['instructions']=listing(b,pro,hi,m) if pro>=0 and s['flags']&0x20000000 else []
                    exact=[i for i in r['instructions'] if any(i['file_offset']+f['offset']==p and f['size']==4 and f['value']==v for f in i['fields'])];r['classification']='DECODED_ADDRESS_FIELD_CANDIDATE' if exact else 'RAW_POINTER_UNKNOWN';r['adjacent_push_pairs']=push_pairs(b,p,v,m)
                    for pair in r['adjacent_push_pairs']:candidates.append(dict(pair,name=name,reference_file_offset=p,decoded_reference=bool(exact)))
                    for ins in r['instructions']:
                        for field in ins['fields']:
                            loc=offset(m,field['value']);ss=sec(m,loc) if loc is not None else None
                            if not ss or ss['name']!='.rdata':continue
                            end=b.find(b'\0',loc,min(loc+129,ss['offset']+ss['size']))
                            if end<loc+4:continue
                            raw=b[loc:end]
                            if all(32<=c<127 for c in raw) and len(image['nearby_strings'])<32 and all(x['file_offset']!=loc for x in image['nearby_strings']):image['nearby_strings'].append({'file_offset':loc,'va':field['value'],'text':raw.decode()})
                    record['references'].append(r)
                nh.append(record)
            image['names'].append({'name':name,'occurrences':nh})
        seen=set()
        for c in sorted(candidates,key=lambda x:x['reference_file_offset']):
            if c['function_va'] in seen:continue
            seen.add(c['function_va'])
            if len(image['function_candidates'])==8:break
            at=c['function_file_offset'];s=sec(m,at);end=min(at+256,s['offset']+s['size']);image['function_candidates'].append(dict(c,cache=cache(f'{j}_function_{at}.bin',b[at:end]),instructions=listing(b,at,end,m)))
        image['distinct_function_pair_candidates_total']=len({x['function_va'] for x in candidates});out['images'].append(image)
    out['status']='COMPLETE_BOUNDED_NAMED_POINTER_LOOKUP';(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({i['path']:{'names':[{x['name']:[(v['string_file_offset'],v['pointer_count']) for v in x['occurrences']]} for x in i['names']],'function_candidates':[{k:c[k] for k in ('name','function_va','decoded_reference')} for c in i['function_candidates']],'nearby_strings':i['nearby_strings']} for i in out['images']},indent=2))
if __name__=='__main__':main()
