import copy,hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_pe',P.parent/'eye_named_refs/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def graph(g,raw,base):
    nodes={i['va']:i for i in g['instructions']};assert len(nodes)==len(g['instructions']) and list(nodes)==sorted(nodes);outside=set();fieldcount=0
    for at,i in nodes.items():
        code=bytes.fromhex(i['bytes']);assert base<=at<base+len(raw) and raw[at-base:at-base+len(code)]==code and code;pos=0
        while code[pos] in (0xf0,0xf2,0xf3,0x2e,0x36,0x3e,0x26,0x64,0x65,0x66,0x67):pos+=1
        op=code[pos];kind='NORMAL';edges=[at+len(code)];target=None;relative=False
        if op in (0xc2,0xc3,0xca,0xcb):kind='RETURN';edges=[]
        elif op in (0xe8,0xe9,0xeb) or 0x70<=op<=0x7f or 0xe0<=op<=0xe3 or (op==15 and 0x80<=code[pos+1]<=0x8f):
            relative=True;start=pos+(2 if op==15 else 1);value=(at+len(code)+int.from_bytes(code[start:],'little',signed=True))&0xffffffff
            if op==0xe8:kind='DIRECT_CALL';target=value
            else:kind='JUMP' if op in (0xe9,0xeb) else 'CONDITIONAL';edges=[value]+([] if kind=='JUMP' else [at+len(code)])
        elif op==255 and ((code[pos+1]>>3)&7) in (2,3,4,5):kind='INDIRECT_CALL' if ((code[pos+1]>>3)&7) in (2,3) else 'INDIRECT_JUMP';edges=edges if kind=='INDIRECT_CALL' else []
        elif op in (0xcc,0xf4) or code[pos:pos+2]==b'\x0f\x0b':kind='TRAP';edges=[]
        assert i['kind']==kind and i['edges']==edges and i.get('call_target')==target
        for f in i['fields']:
            fieldcount+=1;assert 0<=f['offset'] and f['offset']+f['size']<=len(code)
            if relative and f['kind']=='immediate':assert f['value']&0xffffffff==value
            else:assert int.from_bytes(code[f['offset']:f['offset']+f['size']],'little')==f['value']&((1<<(8*f['size']))-1)
        outside.update(e for e in edges if not base<=e<base+len(raw))
    reached=set();pending=[base]
    while pending:
        at=pending.pop()
        if at in reached or at in outside:continue
        assert at in nodes;reached.add(at);pending+=nodes[at]['edges']
    assert reached==set(nodes) and sorted(outside)==g['outside_edges'] and not g['pending_cap'] and g['unknown_instructions']==[at for at,i in nodes.items() if i['kind'] in ('INDIRECT_JUMP','UNDECODABLE')]
    return len(nodes),fieldcount
def verify(r,b):
    assert r['source_sha256']==hashlib.sha256(b).hexdigest() and r['pe']==h.metadata(b);m=r['pe'];counts=[0,0]
    for f in r['functions']:
        off=h.physical(m,f['va']);s=h.section(m,off);end=min(off+4096,s['offset']+s['size']);raw=(P/f['cache']['path']).read_bytes();assert off==f['file_offset'] and raw==b[off:end] and len(raw)==f['cache']['bytes'] and hashlib.sha256(raw).hexdigest()==f['cache']['sha256']
        for i in f['graph']['instructions']:assert i['file_offset']==h.physical(m,i['va'])
        a=graph(f['graph'],raw,f['va']);counts=[x+y for x,y in zip(counts,a)]
    queue=[{'va':v,'depth':0,'parent':None} for v in [0x809be0,0x576780]];seen=set();selected=[];uninspected=[]
    while queue:
        item=queue.pop(0);v=item['va']
        if v in seen:continue
        seen.add(v);off=h.physical(m,v);s=h.section(m,off) if off is not None else None
        if not s or not s['flags']&0x20000000:uninspected.append(dict(item,reason='NONEXECUTABLE'));continue
        if len(selected)>=10 or item['depth']>2:uninspected.append(dict(item,reason='FUNCTION_CAP' if len(selected)>=10 else 'DEPTH_CAP'));continue
        f=r['functions'][len(selected)];assert all(f[k]==v for k,v in item.items());selected.append(item)
        queue +=[{'va':i['call_target'],'depth':item['depth']+1,'parent':v} for i in f['graph']['instructions'] if i['kind']=='DIRECT_CALL']
    assert len(selected)==len(r['functions'])==10 and uninspected==r['uninspected'];strings=[]
    for f in r['functions']:
        for i in f['graph']['instructions']:
            for field in i['fields']:
                off=h.physical(m,field['value']);s=h.section(m,off) if off is not None else None
                if not s or s['name']!='.rdata':continue
                end=b.find(b'\0',off,min(off+129,s['offset']+s['size']))
                if end<off+4:continue
                raw=b[off:end]
                if all(32<=c<127 for c in raw) and len(strings)<32 and all(x['file_offset']!=off for x in strings):strings.append({'file_offset':off,'va':field['value'],'text':raw.decode()})
    assert strings==r['strings'];return counts
def main():
    r=json.loads((P/'report.json').read_text());assert r['producer_sha256']==sha(P/'run.py') and r['helper_sha256']==sha(P.parent/'eye_named_refs/run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['n148_corrected_sha256']==sha(P.parent/'save_named_flow/report_corrected.json') and r['corpus_sha256']==sha(ROOT/'data/corpus.json')
    for pf in r['preflight']:graph(pf['graph'],bytes.fromhex(pf['code']),0x1000)
    assert len(r['preflight'])==6;b=Path(r['source_path']).read_bytes();counts=verify(r,b);damages=0
    for mode in range(3):
        bad=copy.deepcopy(r)
        if mode==0:bad['functions'][0]['graph']['instructions'][0]['bytes']='90'
        elif mode==1:next(i for i in bad['functions'][0]['graph']['instructions'] if i['edges'])['edges'][0]+=1
        else:bad['uninspected'][0]['reason']='DEPTH_CAP'
        try:verify(bad,b)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'PASS_BUFFER_CFG_BYTE_EDGE_AND_ACQUISITION_AUDIT','functions':10,'cache_bytes':sum(f['cache']['bytes'] for f in r['functions']),'instruction_records':counts[0],'operand_fields':counts[1],'preflight_cases':6,'damage_cases':damages,'uninspected_targets':len(r['uninspected']),'report_sha256':sha(P/'report.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(Path(__file__)),'independent_helper_sha256':sha(P.parent/'eye_named_refs/check.py'),'scope':'Raw bytes/operand arithmetic/branch-class edges/reachable closure/BFS budget, not independently decoded normal instructions, interprocedural semantics or runtime.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
