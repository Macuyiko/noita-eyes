import copy,hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_pe',P.parent/'eye_named_refs/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def verify(r,b):
    assert r['source_sha256']==hashlib.sha256(b).hexdigest() and r['pe']==h.metadata(b);m=r['pe'];assert [f['va'] for f in r['functions'][:2]]==[0xd1c6a0,0xd1c8a0];instructions=fields=0
    for f in r['functions']:
        off=h.physical(m,f['va']);s=h.section(m,off);end=min(off+4096,s['offset']+s['size']);raw=(P/f['cache']['path']).read_bytes();assert f['file_offset']==off and raw==b[off:end] and len(raw)==f['cache']['bytes'] and hashlib.sha256(raw).hexdigest()==f['cache']['sha256'];at=off;calls=[];branches=[];returns=[]
        for k,i in enumerate(f['instructions']):
            code=bytes.fromhex(i['bytes']);assert at==i['file_offset'] and h.address(m,at)==i['va'] and code==b[at:at+len(code)] and at+len(code)<=end;at+=len(code);instructions+=1
            if code in (b'\xc3',b'\xf3\xc3') or code[:1]==b'\xc2':returns.append(k)
            if code[:1]==b'\xe8':assert len(code)==5;calls.append({'call_va':i['va'],'call_file_offset':i['file_offset'],'target_va':i['va']+5+int.from_bytes(code[1:],'little',signed=True)})
            for x in i['fields']:
                fields+=1;assert 0<=x['offset'] and x['offset']+x['size']<=len(code);encoded=h.u(code,x['offset'],x['size']);relative=code[0] in (0xe8,0xe9,0xeb,0xe0,0xe1,0xe2,0xe3) or 0x70<=code[0]<=0x7f or (code[0]==15 and 0x80<=code[1]<=0x8f)
                if relative and x['kind']=='immediate':value=(i['va']+len(code)+int.from_bytes(code[x['offset']:x['offset']+x['size']],'little',signed=True))&0xffffffff;assert value==x['value']&0xffffffff
                else:assert encoded==x['value']&((1<<(8*x['size']))-1)
                if relative and code[0]!=0xe8 and x['kind']=='immediate':branches.append({'from_va':i['va'],'target_va':x['value'],'target_in_listing':x['value'] in {z['va'] for z in f['instructions']}})
        assert calls==f['calls'] and branches==f['branches'] and returns==[len(f['instructions'])-1] and f['ends_at_ret'] and at-off==f['decoded_bytes'] and f['all_direct_branch_targets_in_listing']==all(x['target_in_listing'] for x in branches)
    common={x['target_va'] for x in r['functions'][1]['calls']};targets=[]
    for x in r['functions'][0]['calls']:
        v=x['target_va'];loc=h.physical(m,v);s=h.section(m,loc) if loc is not None else None
        if v in common and v not in [0xd1c6a0,0xd1c8a0] and v not in targets and s and s['flags']&0x20000000:targets.append(v)
    assert targets==r['shared_targets_all'] and targets[:8]==[f['va'] for f in r['functions'][2:]] and targets[8:]==r['shared_targets_uninspected'];assert len(r['functions'])==6 and not r['strings']
    return instructions,fields
def main():
    original=json.loads((P/'report.json').read_text());r=json.loads((P/'report_corrected.json').read_text());c=r['correction'];assert c['original_report_sha256']==sha(P/'report.json') and c['corrector_sha256']==sha(P/'correct_record.py');assert original['producer_sha256']==r['producer_sha256']==sha(P/'run.py') and r['helper_sha256']==sha(P.parent/'eye_named_refs/run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['corpus_sha256']==sha(ROOT/'data/corpus.json') and r['n147_report_sha256']==sha(P.parent/'eye_named_refs/report.json')
    assert c['changes']==[{'va':0xdfccca,'original_instruction_count':10,'corrected_instruction_count':3,'first_return_mnemonic':'repz ret'}]
    for a,f in zip(original['functions'],r['functions']):
        assert a['cache']==f['cache'] and a['va']==f['va']
        if a['va']!=0xdfccca:assert a==f
        else:assert f['instructions']==a['instructions'][:3] and a['decoded_bytes']-f['decoded_bytes']==24
    pf=r['preflight'];raw=bytes.fromhex(pf['rel32_fixture']);assert raw[0]==232 and 0x1000+5+int.from_bytes(raw[1:5],'little',signed=True)==0x1234 and raw[5]==195 and pf['shared_selection']==[0x1234,0x1700] and pf['first_ret_instruction_count']==2
    b=Path(r['source_path']).read_bytes();counts=verify(r,b);damages=0
    for mode in range(3):
        bad=copy.deepcopy(r)
        if mode==0:bad['shared_targets_all'][0]+=1
        elif mode==1:bad['functions'][0]['cache']['sha256']='0'*64
        else:bad['functions'][0]['decoded_bytes']+=1
        try:verify(bad,b)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'PASS_SAVE_PATH_BYTES_SHARED_GATES_AND_RET_CORRECTION','functions':6,'cache_bytes':24576,'instruction_records':counts[0],'operand_fields':counts[1],'damage_cases':damages,'report_sha256':sha(P/'report.json'),'corrected_report_sha256':sha(P/'report_corrected.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(Path(__file__)),'independent_helper_sha256':sha(P.parent/'eye_named_refs/check.py'),'scope':'Static byte/address/call/selection/return-boundary evidence; not a complete decompiler, dataflow proof, algorithm identity or runtime test.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
