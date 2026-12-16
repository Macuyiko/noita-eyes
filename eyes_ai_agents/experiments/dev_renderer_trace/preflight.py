import hashlib,json,struct
from pathlib import Path
from static import fingerprint
HERE=Path(__file__).resolve().parent
def assemble(va,absolute):
    out=bytearray(b'\x55\x8b\xec\x68'+struct.pack('<I',absolute))
    call=len(out);out.extend(b'\xe8'+struct.pack('<i',absolute+0x2000-(va+call+5)))
    out.extend(b'\xa1'+struct.pack('<I',absolute+0x3000)+b'\x83\xc0\x2a');jump=len(out);out.extend(b'\x0f\x85'+struct.pack('<i',absolute+0x4000-(va+jump+6)));out.extend(b'\x90'*120+b'\xc3');return bytes(out)
base=0x400000;a=assemble(0x401000,0x401234);b=assemble(0x501000,0x501432);fp=fingerprint(a,0x401000,base,0x200000);raw=bytes.fromhex(fp['bytes']);mask=bytes.fromhex(fp['mask'])
def equal(data):return all(not m or x==y for x,y,m in zip(raw,data,mask)) and len(data)>=len(raw)
assert equal(a) and equal(b);bad=bytearray(b);bad[0]^=1;assert not equal(bad)
relative=0
for field in fp['fields']:
    if field['kind']=='relative_branch':
        at=field['fingerprint_offset'];delta=int.from_bytes(raw[at:at+field['size']],'little',signed=True);destination=field['instruction_va']+field['instruction_size']+delta;assert destination==field['value'];relative+=1
assert relative==2 and fp['concrete_bytes']>=32 and {f['kind'] for f in fp['fields']}=={'relative_branch','image_memory','image_immediate'}
report=dict(status='PASS_STATIC_FINGERPRINT_ONLY',synthetic_relocation_matches=2,unmasked_opcode_negative=1,independent_relative_destinations=relative,synthetic_fingerprint=fp,hashes={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['PROTOCOL.md','static.py','preflight.py']},meaning='Masking correctness only, not functionidentity or cipher/source proof.')
(HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='synthetic_fingerprint'},indent=2))
