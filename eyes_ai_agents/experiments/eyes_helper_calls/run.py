import hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('bounded_cfg',P.parent/'save_buffer_transform/run.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def main():
    fixtures=h.preflight();prior=json.loads((P.parent/'eye_asset_peer/report.json').read_text())
    caller=next(f for f in prior['images'][0]['functions'] if f['va']==0x61ec60)
    targets=[i['call_target'] for i in caller['graph']['instructions'] if i['kind']=='DIRECT_CALL'];assert targets==[0x61e880,0x61eaf0,0x61e5c0,0x8d8a70]
    source=Path(prior['images'][0]['path']);b=source.read_bytes();assert sha(source)=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd';m=h.h.pe(b);functions=[]
    (P/'cache').mkdir(exist_ok=True)
    for v in targets:
        off=h.h.offset(m,v);s=h.h.sec(m,off);assert s['flags']&0x20000000;end=min(off+4096,s['offset']+s['size']);raw=b[off:end];p=P/'cache'/(hex(v)+'.bin');assert not p.exists();p.write_bytes(raw);g=h.cfg(raw,v)
        for i in g['instructions']:i['file_offset']=h.h.offset(m,i['va'])
        functions.append({'va':v,'file_offset':off,'cache':{'path':'cache/'+p.name,'sha256':sha(p),'bytes':len(raw)},'graph':g})
    strings=[];calls=[]
    for f in functions:
        for i in f['graph']['instructions']:
            if i['kind'] in ('DIRECT_CALL','INDIRECT_CALL'):calls.append({'parent_va':f['va'],'site_va':i['va'],'kind':i['kind'],'target_va':i['call_target']})
            for a in i['fields']:
                off=h.h.offset(m,a['value']);s=h.h.sec(m,off) if off is not None else None
                if not s or s['name']!='.rdata':continue
                end=b.find(b'\0',off,min(off+129,s['offset']+s['size']))
                if end<off+4:continue
                raw=b[off:end]
                if all(32<=c<127 for c in raw) and len(strings)<32 and not any(x['file_offset']==off for x in strings):strings.append({'file_offset':off,'va':a['value'],'text':raw.decode()})
    out={'status':'BOUNDED_FOUR_CALLEE_OBSERVATION','source_path':str(source),'source_sha256':sha(source),'pe':m,'functions':functions,'uninspected_calls':calls,'strings':strings,'preflight':fixtures,'protocol_sha256':sha(P/'PROTOCOL.md'),'producer_sha256':sha(Path(__file__)),'cfg_helper_sha256':sha(P.parent/'save_buffer_transform/run.py'),'pe_helper_sha256':sha(P.parent/'eye_named_refs/run.py'),'parent_report_sha256':sha(P.parent/'eye_asset_peer/report.json'),'corpus_sha256':sha(ROOT/'data/corpus.json')}
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n')
    lines=[]
    for f in functions:
        lines.append('FUNCTION '+hex(f['va']));lines.extend(hex(i['va'])+' '+i['bytes']+' '+i.get('mnemonic','?')+' '+i.get('operands','') for i in f['graph']['instructions'])
    (P/'listing.txt').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'functions':[{'va':hex(f['va']),'instructions':len(f['graph']['instructions']),'outside':f['graph']['outside_edges'],'unknown':f['graph']['unknown_instructions'],'pending':f['graph']['pending_cap']} for f in functions],'strings':strings,'uninspected_calls':calls},indent=2))
if __name__=='__main__':main()
