import hashlib
import importlib.util
import json
import struct
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
h=module('cfg_small',P.parent/'save_buffer_transform/run.py')
ops=module('storage_ops',P.parent/'installed_binary/operands.py')
CONST=0x0e4bc7e0

def gate(graph):
    ins=graph['instructions']
    anchor=any(i.get('mnemonic')=='xor' and any(f['kind']=='immediate' and f['value']==CONST for f in i['fields']) for i in ins)
    bounds={f['value'] for i in ins if i.get('mnemonic')=='cmp' for f in i['fields'] if f['kind']=='immediate'}
    return anchor and {9,1000}<=bounds

def callees(graph):
    ins=graph['instructions'];out=[]
    for k,i in enumerate(ins):
        if i['kind']!='DIRECT_CALL' or k==0:continue
        prev=ins[k-1]
        if prev['va']+len(bytes.fromhex(prev['bytes']))!=i['va']:continue
        if prev.get('mnemonic')!='cvttss2si' or not prev.get('operands','').startswith('ecx,'):continue
        if any(j.get('mnemonic')=='cvttss2si' and j.get('operands','').startswith('edx,') and i['va']-128<=j['va']<i['va'] for j in ins):out.append(i)
    return out

def main():
    fixtures=h.preflight()
    # Gate assertions on independent tiny instruction streams.
    valid=h.cfg(bytes.fromhex('35e0c74b0e83f80981fbe8030000c3'),0x1000)
    assert gate(valid)
    assert not gate(h.cfg(bytes.fromhex('35e1c74b0e83f80981fbe8030000c3'),0x1000))
    assert not gate(h.cfg(bytes.fromhex('35e0c74b0e83f809c3'),0x1000))
    prior=json.loads((P.parent/'eyes_placement/report.json').read_text())
    assert gate(prior['contexts'][0]['graph']) and len(callees(prior['contexts'][0]['graph']))==1
    (P/'cache').mkdir(exist_ok=True)
    results=[]
    for filename,expected in [('noita.exe','808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'),
                              ('noita_dev.exe','d2f7dbeff72b785bdadd068870343d2821cf4bd2f6c58125fe6a90a1b0900285')]:
        source=Path('D:/SteamLibrary/steamapps/common/Noita')/filename;b=source.read_bytes();assert sha(b)==expected
        pe=h.h.pe(b);matches=[];at=0
        while True:
            at=b.find(struct.pack('<I',CONST),at)
            if at<0:break
            s=h.h.sec(pe,at);matches.append(dict(file_offset=at,section=s['name'] if s else None,executable=bool(s and s['flags']&0x20000000)));at+=1
        contexts=[]
        for candidate in [x for x in matches if x['executable']][:4]:
            off=candidate['file_offset'];s=h.h.sec(pe,off)
            start=b.rfind(b'\x55\x8b\xec',max(s['offset'],off-2048),off+1)
            if start<0:contexts.append(dict(candidate=candidate,status='UNKNOWN_NO_PROLOGUE'));continue
            end=min(s['offset']+s['size'],off+8192);raw=b[start:end];va=h.h.va(pe,start)
            path=P/'cache'/f'{filename}_{off}.bin';assert not path.exists();path.write_bytes(raw)
            graph=h.cfg(raw,va);qualified=gate(graph);calls=callees(graph) if qualified else []
            item=dict(candidate=candidate,start_file=start,end_file=end,va=va,cache='cache/'+path.name,
                      cache_sha256=sha(raw),graph=graph,placement_gate=qualified,callee_gate_sites=calls)
            if qualified and len(calls)==1:
                target=calls[0]['call_target'];pos=h.h.offset(pe,target);ts=h.h.sec(pe,pos)
                if ts and ts['flags']&0x20000000:
                    stop=min(ts['offset']+ts['size'],pos+8192);code=b[pos:stop]
                    dest=P/'cache'/f'{filename}_callee_{target:x}.bin';assert not dest.exists();dest.write_bytes(code)
                    listing=ops.listing(code,target)
                    # Bounded linear listing only; don't treat bytes beyond first RET as the same function.
                    first_return=next((k for k,i in enumerate(listing) if i['mnemonic'] in ('ret','retn')),None)
                    relevant=listing if first_return is None else listing[:first_return+1]
                    callee=dict(va=target,start_file=pos,end_file=stop,cache='cache/'+dest.name,
                                cache_sha256=sha(code),instructions=relevant,first_return_found=first_return is not None)
                    try:
                        callee['collected']=ops.collect(relevant);callee['collector_status']='GRAMMAR_MATCH'
                    except (AssertionError,KeyError,IndexError,StopIteration) as exc:
                        callee['collector_status']='UNKNOWN_GRAMMAR_MISMATCH';callee['collector_error']=str(exc)
                    item['callee']=callee
            contexts.append(item)
        results.append(dict(filename=filename,path=str(source),sha256=sha(b),pe=pe,matches=matches,contexts=contexts))
    result=dict(images=results,fixtures=fixtures,code_sha256=sha(Path(__file__).read_bytes()),
                plan_sha256=sha((P/'PLAN.md').read_bytes()),cfg_sha256=sha((P.parent/'save_buffer_transform/run.py').read_bytes()),
                pe_helper_sha256=sha((P.parent/'eye_named_refs/run.py').read_bytes()),
                collector_sha256=sha((P.parent/'installed_binary/operands.py').read_bytes()),
                prior_sha256=sha((P.parent/'eyes_placement/report.json').read_bytes()),
                corpus_sha256=sha((ROOT/'data/corpus.json').read_bytes()))
    (P/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=[]
    for image in results:
        for item in image['contexts']:
            lines.append(image['filename']+' CONTEXT '+str(item['candidate']))
            lines.extend(hex(i['va'])+' '+i['bytes']+' '+i.get('mnemonic','?')+' '+i.get('operands','') for i in item.get('graph',{}).get('instructions',[]))
            if 'callee' in item:
                lines.append('CALLEE '+hex(item['callee']['va']))
                lines.extend(hex(i['va'])+' '+i['bytes']+' '+i['mnemonic']+' '+i['op_str'] for i in item['callee']['instructions'])
    (P/'listing.txt').write_text('\n'.join(lines)+'\n')
    print(json.dumps([dict(filename=i['filename'],matches=i['matches'],contexts=[dict(va=hex(c.get('va',0)),gate=c.get('placement_gate'),calls=len(c.get('callee_gate_sites',[])),callee=c.get('callee',{}).get('collector_status'),outside=c.get('graph',{}).get('outside_edges'),unknown=c.get('graph',{}).get('unknown_instructions')) for c in i['contexts']]) for i in results],indent=2))

if __name__=='__main__':main()
