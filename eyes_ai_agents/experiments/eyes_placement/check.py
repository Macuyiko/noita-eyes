"""Raw PE/reference/cache/scalar audit, independent of producer imports."""
import hashlib
import json
import struct
from pathlib import Path

p=Path(__file__).resolve().parent
root=p.parent.parent
sha=lambda x:hashlib.sha256(x).hexdigest()
r=json.loads((p/'report.json').read_text())
d=json.loads((p/'data.json').read_text())
b=Path(r['source']).read_bytes()
assert sha(b)==r['source_sha256']==d['source_sha256']
assert r['code_sha256']==sha((p/'run.py').read_bytes())
assert d['code_sha256']==sha((p/'read_data.py').read_bytes())
assert d['report_sha256']==sha((p/'report.json').read_bytes())
plan=(p/'PLAN.md').read_bytes()
initial=plan.split(b'\nPost-listing data-read addendum')[0]
assert r['plan_sha256']==sha(initial)
assert d['plan_with_addendum_sha256']==sha(plan)
assert r['corpus_sha256']==sha((root/'data/corpus.json').read_bytes())
assert r['cfg_sha256']==sha((p.parent/'save_buffer_transform/run.py').read_bytes())
assert r['pe_helper_sha256']==sha((p.parent/'eye_named_refs/run.py').read_bytes())
pe=struct.unpack_from('<I',b,0x3c)[0]
assert b[pe:pe+4]==b'PE\0\0'
n=struct.unpack_from('<H',b,pe+6)[0]
optional=struct.unpack_from('<H',b,pe+20)[0]
base=struct.unpack_from('<I',b,pe+24+28)[0]
sections=[]
for k in range(n):
    at=pe+24+optional+40*k
    vs,rva,size,off=struct.unpack_from('<4I',b,at+8)
    flags=struct.unpack_from('<I',b,at+36)[0]
    sections.append((rva,size,off,flags))
def offset(v):
    return next(off+v-base-rva for rva,size,off,flags in sections if base+rva<=v<base+rva+size)
target=0x61ed60
candidates=[]
for rva,size,off,flags in sections:
    if not flags&0x20000000:continue
    # Independent byte search for opcodes, then unsigned relative arithmetic.
    for opcode in (b'\xe8',b'\xe9'):
        at=off
        while True:
            at=b.find(opcode,at,off+size-4)
            if at<0:break
            disp=int.from_bytes(b[at+1:at+5],'little')
            va=base+rva+at-off
            if (va+5+disp)%2**32==target:
                candidates.append(dict(file_offset=at,va=va,bytes=b[at:at+5].hex()))
            at+=1
assert sorted(candidates,key=lambda x:x['file_offset'])==r['branch_candidates']
assert len(candidates)==1 and len(r['contexts'])==1
assert b.find(struct.pack('<I',target))==-1 and r['pointer_candidates']==[] and r['pointer_contexts']==[]
c=r['contexts'][0]
raw=(p/c['cache']).read_bytes()
assert raw==b[c['start_file']:c['end_file']] and sha(raw)==c['cache_sha256']
assert c['start_va']==0x61fe80 and raw.startswith(b'\x55\x8b\xec')
assert c['start_file']==b.rfind(b'\x55\x8b\xec',candidates[0]['file_offset']-2048,candidates[0]['file_offset']+1)
assert c['end_file']==candidates[0]['file_offset']+2048
g=c['graph'];assert not g['outside_edges'] and not g['pending_cap'] and not g['unknown_instructions']
inst={i['va']:i for i in g['instructions']}
for v,i in inst.items():
    code=bytes.fromhex(i['bytes']);assert b[offset(v):offset(v)+len(code)]==code
    assert all(e in inst for e in i['edges'])
    if code[0]==0xe8:
        assert i['kind']=='DIRECT_CALL' and (v+5+int.from_bytes(code[1:],'little',signed=True))%2**32==i['call_target']
assert inst[0x620129]==c['candidate_instruction'] and inst[0x620129]['call_target']==target
# Exact instruction bindings supporting the limited manual interpretation.
pins={0x61ff61:'83e001',0x61ff66:'83fbff',0x61ff74:'3bd8',
      0x61ff8f:'69c9a7410000',0x61ff9f:'69c0ffffff7f',
      0x620071:'81fbe8030000',0x62008f:'83f809',
      0x6200b5:'ff75ec',0x620129:'e832ecffff'}
for v,code in pins.items():assert inst[v]['bytes']==code
for x in d['values']:
    at=offset(x['va']);raw=bytes.fromhex(x['bytes'])
    assert x['file_offset']==at and b[at:at+len(raw)]==raw
    value=raw[:-1].decode('ascii') if x['format']=='ASCII_NUL' else struct.unpack('<'+x['format'],raw)[0]
    assert x['value']==value
# Bind the existing N115 listing to bytes and its coordinate-local occurrences.
oldpath=p.parent/'installed_binary/disassembly.json'
old=json.loads(oldpath.read_text())
assert old['executable_sha256']==sha(b)
refs=[]
for i in old['instructions']:
    code=bytes.fromhex(i['bytes']);assert b[i['file_offset']:i['file_offset']+len(code)]==code
    if '[ebp - 0x64]' in i['op_str'] or '[ebp - 0x68]' in i['op_str']:refs.append(i['va'])
assert refs==[0x61ed8b,0x61ed8e,0x61fe24,0x61fe2a]
out=dict(status='PASS',branch_candidates=len(candidates),pointer_candidates=0,
         caller_instruction_bytes_checked=len(inst),coordinate_local_references=refs,
         report_sha256=sha((p/'report.json').read_bytes()),data_sha256=sha((p/'data.json').read_bytes()),
         old_listing_sha256=sha(oldpath.read_bytes()),audit_code_sha256=sha(Path(__file__).read_bytes()),
         interpretation='Manual static reading; not formal semantics or runtime verification')
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
