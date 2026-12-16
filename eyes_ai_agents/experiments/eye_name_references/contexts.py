import hashlib,json
from pathlib import Path
import capstone
from static import file_to_va,va_to_file
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def text_at(data,m,value):
    at=va_to_file(m,value)
    if at is None or not any(s['name']=='.rdata' and s['file_offset']<=at<s['file_offset']+s['size'] for s in m['sections']):return None
    end=data.find(b'\0',at,at+129)
    if end<at+1:return None
    b=data[at:end]
    if not all(32<=v<127 for v in b):return None
    return dict(va=value,file_offset=at,text=b.decode())
probe=read(HERE/'probe.json');decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);decoder.detail=True;contexts=[];thirds=0
for image in probe['images']:
    data=Path(image['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==image['sha256'];m=image['pe'];seen=set()
    refs=sorted((r for name in image['names'] for r in name['references']),key=lambda r:r['file_offset'])
    for ref in refs:
        lo,hi=ref['window'];positions=[]
        for at in range(lo,ref['file_offset']-2):
            if data[at:at+3]==b'\x55\x8b\xec':positions.append(at)
        if not positions:continue
        begin=positions[-1]
        if begin in seen:continue
        seen.add(begin);listing=[];names=[];third=None
        for ins in decoder.disasm(data[begin:hi],file_to_va(m,begin)):
            at=va_to_file(m,ins.address);row=dict(file_offset=at,va=ins.address,bytes=ins.bytes.hex(),mnemonic=ins.mnemonic,op_str=ins.op_str)
            if ins.mnemonic=='push' and ins.operands[0].type==capstone.CS_OP_IMM:
                value=ins.operands[0].imm;literal=text_at(data,m,value)
                if literal:
                    if literal['text'] in ['ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing']:names.append(literal['text']);row['exact_name_literal']=literal
                    elif len(set(names))==2 and third is None and thirds<8:third=literal;row['adjacent_literal']=literal;thirds+=1
            listing.append(row)
            if ins.mnemonic.startswith('ret'):break
        contexts.append(dict(filename=image['filename'],begin_file_offset=begin,range=[begin,hi],evidence_reference=ref['file_offset'],listing=listing,exact_names=names,adjacent_literal=third))
assert len(contexts)<=8 and thirds<=8
result=dict(probe_sha256=sha(HERE/'probe.json'),rule_sha256=sha(HERE/'CONTEXT_RULE.md'),code_sha256=sha(HERE/'contexts.py'),contexts=contexts,adjacent_literals=thirds,scope='Existing observed-prologue reference contexts only; no callback/callee or cipher-semantic claim.')
with (HERE/'contexts.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
for c in contexts:print(c['filename'],hex(c['begin_file_offset']),c['exact_names'],c['adjacent_literal'])
print('contexts',len(contexts))
