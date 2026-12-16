import hashlib,importlib.metadata,importlib.util,json,re,struct
from pathlib import Path
import capstone
P=Path(__file__).resolve().parent;ROOT=P.parents[1];ASSET=b'data/particles/eye.xml';SOURCE=0x61ec60;EXPECTED=['808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd','d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285'];sha=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('bounded_cfg',P.parent/'save_buffer_transform/run.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def all_hits(b,pattern):
    out=[];at=0
    while (at:=b.find(pattern,at))>=0:out.append(at);at+=1
    return out
def cache(label,raw):
    path=P/'cache'/label;path.parent.mkdir(exist_ok=True);assert not path.exists();path.write_bytes(raw);return {'path':'cache/'+label,'bytes':len(raw),'sha256':sha(raw)}
def graph(b,m,off,end):
    g=h.cfg(b[off:end],h.h.va(m,off))
    for i in g['instructions']:i['file_offset']=h.h.offset(m,i['va'])
    return g
def field_ref(g,p,v):return any(i['file_offset']+f['offset']==p and f['size']==4 and f['value']==v for i in g['instructions'] for f in i['fields'])
def preflight():
    b=bytearray(2048);b[:2]=b'MZ';struct.pack_into('<I',b,60,128);b[128:132]=b'PE\0\0';struct.pack_into('<HH',b,132,332,2);struct.pack_into('<H',b,148,224);struct.pack_into('<H',b,152,267);struct.pack_into('<I',b,180,0x400000)
    for i,(name,rva,off,flags) in enumerate([(b'.text',4096,512,0x60000020),(b'.rdata',8192,1024,0x40000040)]):q=376+i*40;b[q:q+len(name)]=name;struct.pack_into('<4I',b,q+8,512,rva,512,off);struct.pack_into('<I',b,q+36,flags)
    b[1024:1024+len(ASSET)+1]=ASSET+b'\0';code=b'\x55\x8b\xec\x68'+struct.pack('<I',0x402000)+b'\xe8'+struct.pack('<i',0x401080-(0x401008+5))+b'\xf3\xc3';b[512:512+len(code)]=code;m=h.h.pe(b);g=graph(b,m,512,544);assert h.h.va(m,1024)==0x402000 and h.h.offset(m,0x402000)==1024 and all_hits(b,ASSET+b'\0')==[1024] and all_hits(b,struct.pack('<I',0x402000))==[516] and b.rfind(b'\x55\x8b\xec',512,516)==512 and field_ref(g,516,0x402000) and any(i['call_target']==0x401080 for i in g['instructions']) and g['instructions'][-1]['mnemonic']=='repz ret';assert [i['va'] for i in h.cfg(bytes.fromhex('eb01c390c3'),0x1000)['instructions']]==[0x1000,0x1003,0x1004]
    return {'fixture_sha256':sha(b),'pointer_field_file_offset':516,'prologue_file_offset':512,'relative_target_va':0x401080,'prefixed_return':True,'branch_over_return':True}
def main():
    pf=preflight();records=[];images=[];metas=[];functions=[];totalcache=0
    for index,filename in enumerate(['noita.exe','noita_dev.exe']):
        source=Path('D:/SteamLibrary/steamapps/common/Noita')/filename;b=source.read_bytes();assert sha(b)==EXPECTED[index];m=h.h.pe(b);images.append(b);metas.append(m);record={'filename':filename,'path':str(source),'sha256':sha(b),'bytes':len(b),'pe':m,'asset_occurrences':[],'functions':[],'candidate_entries_truncated':False};found={}
        def acquire(v,role):
            if v in found:found[v]['roles'].append(role);return found[v]
            off=h.h.offset(m,v);s=h.h.sec(m,off);assert s and s['flags']&0x20000000;end=min(off+4096,s['offset']+s['size']);f={'va':v,'file_offset':off,'roles':[role],'cache':cache(str(index)+'_function_'+hex(v)+'.bin',b[off:end]),'graph':graph(b,m,off,end)};found[v]=f;record['functions'].append(f);return f
        if index==0:acquire(SOURCE,'known_post_unpacking_helper')
        occurrences=all_hits(b,ASSET+b'\0');record['asset_occurrence_count']=len(occurrences);record['asset_occurrences_truncated']=len(occurrences)>4;entries=[]
        for oi,off in enumerate(occurrences[:4]):
            va=h.h.va(m,off);pointers=all_hits(b,struct.pack('<I',va));o={'file_offset':off,'va':va,'pointer_count':len(pointers),'pointers_truncated':len(pointers)>8,'references':[]}
            for ri,p in enumerate(pointers[:8]):
                s=h.h.sec(m,p);ref={'pointer_file_offset':p,'pointer_va':h.h.va(m,p),'prologue_file_offset':None,'candidate_entry':None,'qualified':False}
                if s:
                    lo=max(s['offset'],p-256);end=min(s['offset']+s['size'],p+256);ref['window_start']=lo;ref['cache']=cache(str(index)+'_ref_'+str(oi)+'_'+str(ri)+'.bin',b[lo:end]);pro=b.rfind(b'\x55\x8b\xec',max(s['offset'],p-2048),p)
                    if s['flags']&0x20000000 and pro>=0:
                        ref['prologue_file_offset']=pro;v=h.h.va(m,pro);ref['candidate_entry']=v
                        if v not in entries:entries.append(v)
                o['references'].append(ref)
            record['asset_occurrences'].append(o)
        record['candidate_entries_all']=entries;record['candidate_entries_truncated']=len(entries)>8
        for v in entries[:8]:acquire(v,'exact_asset_reference_candidate')
        for o in record['asset_occurrences']:
            for ref in o['references']:
                if ref['candidate_entry'] in found:ref['qualified']=field_ref(found[ref['candidate_entry']]['graph'],ref['pointer_file_offset'],o['va'])
        record['qualified_entries']=sorted({ref['candidate_entry'] for o in record['asset_occurrences'] for ref in o['references'] if ref['qualified']});functions.append(found);records.append(record)
    sourcebytes=images[0];sm=metas[0];off=0x21f22e;assert sourcebytes[off]==0xe8;known_target=h.h.va(sm,off)+5+int.from_bytes(sourcebytes[off+1:off+5],'little',signed=True);assert known_target==SOURCE
    asset_values={o['va'] for o in records[0]['asset_occurrences']};source_contains=any(f['value'] in asset_values and f['size']==4 for i in functions[0][SOURCE]['graph']['instructions'] for f in i['fields']);dev=records[1];truncated=dev['asset_occurrences_truncated'] or dev['candidate_entries_truncated'] or any(o['pointers_truncated'] for o in dev['asset_occurrences']);gate=source_contains and len(dev['qualified_entries'])==1 and not truncated;callers=[];raw_callers=[]
    if gate:
        target=dev['qualified_entries'][0];b=images[1];m=metas[1]
        for s in m['sections']:
            if s['name']!='.text' or not s['flags']&0x20000000:continue
            lo=s['offset'];end=lo+s['size']
            for match in re.finditer(b'\xe8',b[lo:end]):
                p=lo+match.start()
                if p+5<=end and h.h.va(m,p)+5+int.from_bytes(b[p+1:p+5],'little',signed=True)==target:raw_callers.append(p)
        raw_callers.sort()
        for index,p in enumerate(raw_callers[:8]):
            s=h.h.sec(m,p);lo=max(s['offset'],p-1024);end=min(s['offset']+s['size'],p+1024);pro=b.rfind(b'\x55\x8b\xec',lo,p);g=graph(b,m,pro,end) if pro>=0 else None;qualified=bool(g and any(i['file_offset']==p and i['kind']=='DIRECT_CALL' and i['call_target']==target for i in g['instructions']));callers.append({'call_file_offset':p,'call_va':h.h.va(m,p),'target_va':target,'window_start':lo,'prologue_file_offset':pro if pro>=0 else None,'cache':cache('1_caller_'+str(index)+'.bin',b[lo:end]),'graph':g,'qualified':qualified})
    strings=[]
    for index,record in enumerate(records):
        b=images[index];m=metas[index];graphs=[f['graph'] for f in record['functions']]+([c['graph'] for c in callers if c['graph']] if index==1 else [])
        for g in graphs:
            for i in g['instructions']:
                for f in i['fields']:
                    loc=h.h.offset(m,f['value']);s=h.h.sec(m,loc) if loc is not None else None
                    if not s or s['name']!='.rdata':continue
                    end=b.find(b'\0',loc,min(loc+129,s['offset']+s['size']))
                    if end<loc+4:continue
                    raw=b[loc:end]
                    if all(32<=c<127 for c in raw) and len(strings)<32 and all(x['image']!=index or x['file_offset']!=loc for x in strings):strings.append({'image':index,'file_offset':loc,'va':f['value'],'text':raw.decode()})
    cached=[f['cache'] for r in records for f in r['functions']]+[x['cache'] for r in records for o in r['asset_occurrences'] for x in o['references'] if 'cache' in x]+[c['cache'] for c in callers];total=sum(c['bytes'] for c in cached);assert total<=118784
    out={'status':'CANDIDATE_PEER_GATE_OPEN' if gate else 'UNKNOWN_ASSET_PEER_GATE_CLOSED','source_helper_va':SOURCE,'source_helper_contains_asset_operand':source_contains,'dev_inventory_truncated':truncated,'gate':gate,'known_source_call':{'file_offset':off,'va':h.h.va(sm,off),'target_va':known_target,'bytes':sourcebytes[off:off+5].hex()},'images':records,'dev_raw_caller_offsets':raw_callers,'dev_raw_callers_truncated':len(raw_callers)>8,'dev_callers':callers,'strings':strings,'total_cached_code_bytes':total,'preflight':pf,'protocol_sha256':sha((P/'PROTOCOL.md').read_bytes()),'producer_sha256':sha(Path(__file__).read_bytes()),'cfg_helper_sha256':sha((P.parent/'save_buffer_transform/run.py').read_bytes()),'pe_helper_sha256':sha((P.parent/'eye_named_refs/run.py').read_bytes()),'n115_listing_sha256':sha((P.parent/'installed_binary/disassembly.json').read_bytes()),'n121_report_sha256':sha((P.parent/'dev_renderer_trace/report.json').read_bytes()),'corpus_sha256':sha((ROOT/'data/corpus.json').read_bytes()),'tools':{'capstone_package':importlib.metadata.version('capstone'),'capstone_binding':capstone.__version__}}
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n');lines=[]
    for index,r in enumerate(records):
        for f in r['functions']:
            lines.append('IMAGE'+str(index)+' FUNCTION'+hex(f['va']))
            lines.extend(hex(i['va'])+' '+i['bytes']+' '+i.get('mnemonic','?')+' '+i.get('operands','') for i in f['graph']['instructions'])
    for c in callers:
        lines.append('DEV CALLER'+hex(c['call_va']))
        if c['graph']:lines.extend(hex(i['va'])+' '+i['bytes']+' '+i.get('mnemonic','?')+' '+i.get('operands','') for i in c['graph']['instructions'])
    (P/'listing.txt').write_text('\n'.join(lines)+'\n');print(json.dumps({'status':out['status'],'source_contains_asset':source_contains,'images':[{'filename':r['filename'],'occurrences':r['asset_occurrence_count'],'pointer_counts':[o['pointer_count'] for o in r['asset_occurrences']],'qualified_entries':[hex(v) for v in r['qualified_entries']],'function_instruction_counts':[len(f['graph']['instructions']) for f in r['functions']]} for r in records],'raw_dev_callers':len(raw_callers),'qualified_dev_callers':sum(c['qualified'] for c in callers),'strings':strings,'cached_bytes':total},indent=2))
if __name__=='__main__':main()
