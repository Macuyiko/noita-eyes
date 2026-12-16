"""Independent bounded closed-gate byte/address audit; no disassembler import."""
import copy, hashlib, importlib.util, json, struct
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_cfg',P.parent/'save_buffer_transform/check.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
ASSET=b'data/particles/eye.xml\0'
EXPECTED=['808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd','d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285']

def cache(c,expected):
    raw=(P/c['path']).read_bytes()
    assert raw==expected and len(raw)==c['bytes'] and sha(P/c['path'])==c['sha256']
    return len(raw)

def verify(r,images):
    total=0; instructions=0; fields=0; source_contains=False
    assert len(r['images'])==2 and r['source_helper_va']==0x61ec60
    for index,(image,b) in enumerate(zip(r['images'],images)):
        assert image['sha256']==EXPECTED[index]==hashlib.sha256(b).hexdigest() and image['bytes']==len(b)
        m=h.h.metadata(b);assert image['pe']==m
        hits=h.h.matches(b,ASSET)
        assert len(hits)==image['asset_occurrence_count'] and (len(hits)>4)==image['asset_occurrences_truncated']
        assert hits[:4]==[o['file_offset'] for o in image['asset_occurrences']]
        entries=[]; qualified=set()
        for o in image['asset_occurrences']:
            v=h.h.address(m,o['file_offset']);assert o['va']==v
            pointers=h.h.matches(b,v.to_bytes(4,'little'))
            assert len(pointers)==o['pointer_count'] and (len(pointers)>8)==o['pointers_truncated']
            assert pointers[:8]==[ref['pointer_file_offset'] for ref in o['references']]
            for ref in o['references']:
                p=ref['pointer_file_offset'];s=h.h.section(m,p);assert s is not None
                assert ref['pointer_va']==h.h.address(m,p)
                lo=max(s['offset'],p-256);end=min(s['offset']+s['size'],p+256)
                assert lo==ref['window_start'];total+=cache(ref['cache'],b[lo:end])
                start=max(s['offset'],p-2048)
                prologues=h.h.matches(b[start:p],bytes.fromhex('558bec'))
                pro=start+prologues[-1] if prologues and s['flags']&0x20000000 else None
                assert ref['prologue_file_offset']==pro
                entry=h.h.address(m,pro) if pro is not None else None
                assert ref['candidate_entry']==entry
                if entry is not None and entry not in entries:entries.append(entry)
                f=next((f for f in image['functions'] if f['va']==entry),None)
                q=bool(f and any(i['file_offset']+a['offset']==p and a['size']==4 and a['value']==v for i in f['graph']['instructions'] for a in i['fields']))
                assert ref['qualified']==q
                if q:qualified.add(entry)
        assert image['candidate_entries_all']==entries and image['candidate_entries_truncated']==(len(entries)>8)
        assert image['qualified_entries']==sorted(qualified)
        expected=[0x61ec60] if index==0 else []
        expected+= [v for v in entries[:8] if v not in expected]
        assert [f['va'] for f in image['functions']]==expected
        for f in image['functions']:
            off=h.h.physical(m,f['va']);s=h.h.section(m,off);end=min(off+4096,s['offset']+s['size'])
            assert f['file_offset']==off;total+=cache(f['cache'],b[off:end])
            n,k=h.graph(f['graph'],b[off:end],f['va']);instructions+=n;fields+=k
            for i in f['graph']['instructions']:assert i['file_offset']==h.h.physical(m,i['va'])
            if index==0 and f['va']==0x61ec60:
                source_contains=any(a['size']==4 and a['value'] in {o['va'] for o in image['asset_occurrences']} for i in f['graph']['instructions'] for a in i['fields'])
    m=h.h.metadata(images[0]);off=0x21f22e;b=images[0];assert b[off]==0xe8
    call={'file_offset':off,'va':h.h.address(m,off),'target_va':h.h.address(m,off)+5+int.from_bytes(b[off+1:off+5],'little',signed=True),'bytes':b[off:off+5].hex()}
    assert call==r['known_source_call'] and call['target_va']==0x61ec60
    dev=r['images'][1];truncated=dev['asset_occurrences_truncated'] or dev['candidate_entries_truncated'] or any(o['pointers_truncated'] for o in dev['asset_occurrences'])
    gate=source_contains and len(dev['qualified_entries'])==1 and not truncated
    assert r['source_helper_contains_asset_operand']==source_contains and r['dev_inventory_truncated']==truncated and r['gate']==gate
    # This auditor is deliberately scoped to the actual closed-gate result.
    assert not gate and r['status']=='UNKNOWN_ASSET_PEER_GATE_CLOSED'
    assert r['dev_raw_caller_offsets']==[] and not r['dev_raw_callers_truncated'] and r['dev_callers']==[]
    strings=[]
    for index,(image,b) in enumerate(zip(r['images'],images)):
        m=image['pe']
        for f in image['functions']:
            for i in f['graph']['instructions']:
                for a in i['fields']:
                    off=h.h.physical(m,a['value']);s=h.h.section(m,off) if off is not None else None
                    if not s or s['name']!='.rdata':continue
                    terminators=[p for p in range(off,min(off+129,s['offset']+s['size'])) if b[p]==0]
                    if not terminators:continue
                    raw=b[off:terminators[0]]
                    if 4<=len(raw)<=128 and all(32<=c<127 for c in raw) and len(strings)<32 and not any(x['image']==index and x['file_offset']==off for x in strings):strings.append({'image':index,'file_offset':off,'va':a['value'],'text':raw.decode()})
    assert r['strings']==strings and total==r['total_cached_code_bytes'] and total<=118784
    return total,instructions,fields

def preflight(pf):
    b=bytearray(2048);b[:2]=b'MZ';struct.pack_into('<I',b,60,128);b[128:132]=b'PE\0\0'
    for offset,value,size in [(132,332,2),(134,2,2),(148,224,2),(152,267,2),(180,0x400000,4)]:b[offset:offset+size]=value.to_bytes(size,'little')
    for j,(name,rva,off,flags) in enumerate([(b'.text',4096,512,0x60000020),(b'.rdata',8192,1024,0x40000040)]):
        at=376+j*40;b[at:at+len(name)]=name
        for d,v in [(8,512),(12,rva),(16,512),(20,off),(36,flags)]:b[at+d:at+d+4]=v.to_bytes(4,'little')
    b[1024:1024+len(ASSET)]=ASSET
    code=bytes.fromhex('558bec68')+(0x402000).to_bytes(4,'little')+b'\xe8'+(0x401080-0x40100d).to_bytes(4,'little',signed=True)+bytes.fromhex('f3c3');b[512:512+len(code)]=code
    m=h.h.metadata(b);assert h.h.address(m,1024)==0x402000 and h.h.physical(m,0x402000)==1024
    assert h.h.matches(b,ASSET)==[1024] and h.h.matches(b,(0x402000).to_bytes(4,'little'))==[516]
    assert h.h.address(m,520)+5+int.from_bytes(b[521:525],'little',signed=True)==0x401080
    assert pf=={'fixture_sha256':hashlib.sha256(b).hexdigest(),'pointer_field_file_offset':516,'prologue_file_offset':512,'relative_target_va':0x401080,'prefixed_return':True,'branch_over_return':True}
    # Independently specified edge fixtures exercise the imported byte/edge validator.
    for raw, nodes in [(bytes.fromhex('f3c3'),[(0x1000,'f3c3','RETURN',[])]),(bytes.fromhex('eb01c390c3'),[(0x1000,'eb01','JUMP',[0x1003]),(0x1003,'90','NORMAL',[0x1004]),(0x1004,'c3','RETURN',[])])]:
        g={'instructions':[{'va':v,'bytes':c,'kind':k,'edges':e,'call_target':None,'fields':[]} for v,c,k,e in nodes],'outside_edges':[],'pending_cap':False,'unknown_instructions':[]};h.graph(g,raw,0x1000)

def main():
    r=json.loads((P/'report.json').read_text());dependencies={'protocol_sha256':P/'PROTOCOL.md','producer_sha256':P/'run.py','cfg_helper_sha256':P.parent/'save_buffer_transform/run.py','pe_helper_sha256':P.parent/'eye_named_refs/run.py','n115_listing_sha256':P.parent/'installed_binary/disassembly.json','n121_report_sha256':P.parent/'dev_renderer_trace/report.json','corpus_sha256':ROOT/'data/corpus.json'}
    for field,path in dependencies.items():assert r[field]==sha(path)
    preflight(r['preflight']);images=[Path(i['path']).read_bytes() for i in r['images']];total,n,k=verify(r,images);damages=0
    for mode in range(3):
        bad=copy.deepcopy(r)
        if mode==0:bad['images'][0]['asset_occurrences'][0]['va']+=1
        elif mode==1:bad['images'][0]['functions'][0]['cache']['sha256']='0'*64
        else:bad['gate']=True
        try:verify(bad,images)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'PASS_CLOSED_GATE_BYTE_ADDRESS_AUDIT','cached_bytes':total,'instruction_records':n,'operand_fields':k,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'independent_cfg_helper_sha256':sha(P.parent/'save_buffer_transform/check.py'),'independent_pe_helper_sha256':sha(P.parent/'eye_named_refs/check.py'),'scope':'Independent PE/reference/prologue/cache/operand bytes and CFG edge audit, not independent normal-instruction decoding, semantics, runtime or peer absence. Gate closed; dev caller scan unrun.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
