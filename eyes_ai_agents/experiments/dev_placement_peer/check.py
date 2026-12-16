import hashlib
import json
import struct
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
r=json.loads((p/'report.json').read_text())
for field,file in [('code_sha256',p/'run.py'),('plan_sha256',p/'PLAN.md'),
                   ('cfg_sha256',p.parent/'save_buffer_transform/run.py'),
                   ('pe_helper_sha256',p.parent/'eye_named_refs/run.py'),
                   ('collector_sha256',p.parent/'installed_binary/operands.py'),
                   ('prior_sha256',p.parent/'eyes_placement/report.json'),
                   ('corpus_sha256',root/'data/corpus.json')]:assert r[field]==sha(file)
prior=json.loads((p.parent/'installed_binary/extraction.json').read_text())
counts=[]
for image in r['images']:
    b=Path(image['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==image['sha256']
    pe=int.from_bytes(b[60:64],'little');assert b[pe:pe+4]==b'PE\0\0'
    n=int.from_bytes(b[pe+6:pe+8],'little');opt=int.from_bytes(b[pe+20:pe+22],'little')
    base=int.from_bytes(b[pe+52:pe+56],'little');sections=[]
    for j in range(n):
        at=pe+24+opt+40*j
        name=b[at:at+8].rstrip(b'\0').decode('ascii')
        _,rva,size,off=struct.unpack_from('<4I',b,at+8)
        flags=int.from_bytes(b[at+36:at+40],'little');sections.append((name,rva,size,off,flags))
    def offset(v):return next(off+v-base-rva for name,rva,size,off,flags in sections if base+rva<=v<base+rva+size)
    # Independent regex-free four-byte sliding inventory, including non-code.
    needle=(0x0e4bc7e0).to_bytes(4,'little');matches=[]
    for off in range(len(b)-3):
        if b[off:off+4]!=needle:continue
        s=next((s for s in sections if s[3]<=off<s[3]+s[2]),None)
        matches.append(dict(file_offset=off,section=s[0] if s else None,executable=bool(s and s[4]&0x20000000)))
    assert matches==image['matches']
    if image['filename']=='noita_dev.exe':assert matches==[] and image['contexts']==[]
    for context in image['contexts']:
        raw=(p/context['cache']).read_bytes()
        assert raw==b[context['start_file']:context['end_file']]
        assert hashlib.sha256(raw).hexdigest()==context['cache_sha256']
        g=context['graph'];assert not g['outside_edges'] and not g['unknown_instructions'] and not g['pending_cap']
        for i in g['instructions']:
            code=bytes.fromhex(i['bytes']);assert b[offset(i['va']):offset(i['va'])+len(code)]==code
        assert context['va']==0x61fe80 and context['placement_gate'] is True
        assert any(i['bytes']=='35e0c74b0e' for i in g['instructions'])
        assert any(i['bytes']=='83f809' for i in g['instructions'])
        assert any(i['bytes']=='81fbe8030000' for i in g['instructions'])
        assert len(context['callee_gate_sites'])==1
        call=context['callee_gate_sites'][0];assert call['va']==0x620129 and call['call_target']==0x61ed60
        callcode=bytes.fromhex(call['bytes'])
        assert callcode[0]==0xe8 and call['va']+5+int.from_bytes(callcode[1:],'little',signed=True)==call['call_target']
        assert b[offset(call['va'])-4:offset(call['va'])]==bytes.fromhex('f30f2cca')
        callee=context['callee'];code=(p/callee['cache']).read_bytes()
        assert code==b[callee['start_file']:callee['end_file']] and hashlib.sha256(code).hexdigest()==callee['cache_sha256']
        assert callee['collector_status']=='GRAMMAR_MATCH' and callee['first_return_found'] is True
        for i in callee['instructions']:
            data=bytes.fromhex(i['bytes']);assert b[offset(i['va']):offset(i['va'])+len(data)]==data
        cases=callee['collected']['cases'];assert len(cases)==9
        for actual,old in zip(cases,prior['messages']):
            assert actual['pairs']==old['pairs']
            for store in actual['stores']:
                v=store['va'];data=b[offset(v):offset(v)+7]
                assert data[:3]==bytes.fromhex('c745b4' if store['slot']==0 else 'c745b8')
                assert int.from_bytes(data[3:],'little')==store['value']
        assert sum(len(x['pairs']) for x in cases)==150
    counts.append(dict(filename=image['filename'],constant_occurrences=len(matches),contexts=len(image['contexts'])))
out=dict(status='PASS',images=counts,report_sha256=sha(p/'report.json'),
         audit_code_sha256=sha(Path(__file__)),positive_control_pairs=150,
         meaning='Development anchor absence under fixed lookup is UNKNOWN, not function absence')
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
