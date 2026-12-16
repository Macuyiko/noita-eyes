"""Cache bounded static candidate windows and prologue-to-first-return listing."""
import hashlib,importlib.metadata,json,re
from pathlib import Path
import capstone
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
scan=json.loads((HERE/'scan.json').read_text());report=scan['reports'][0];data=Path(report['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==report['sha256']
text=(ROOT/'experiments/input_provenance/resources/xkeeper.php').read_text();starts=[]
for m in re.finditer(r'// ([0-8]) -+',text):
    word=len(re.findall(r'\[\s*0x[0-9a-f]+,\s*0x[0-9a-f]+\s*\]',text[:m.end()]));locations=report['matches'][word]['nearby_immediate_offsets'];assert len(locations)==1
    starts.append(dict(message=int(m.group(1)),word=word,low_offset=locations[0][0],window=[locations[0][0]-128,locations[0][0]-128+4096]))
ranges=[]
for record in starts:
    lo,hi=record['window']
    if ranges and lo<=ranges[-1][1]:ranges[-1][1]=max(hi,ranges[-1][1])
    else:ranges.append([lo,hi])
assert sum(hi-lo for lo,hi in ranges)<=9*4096 and len(ranges)==1
lo,hi=ranges[0];cache=HERE/'selected_window.bin';assert not cache.exists();cache.write_bytes(data[lo:hi])
# Last55 8b ec in the128byte lead before the first matching immediate, preceded
# by int3, is a located boundary candidate, not a recovered source symbol.
lead=starts[0]['low_offset'];prologues=[j for j in range(lo,lead-2) if data[j:j+3]==b'\x55\x8b\xec' and data[j-1]==0xcc];assert len(prologues)==1
begin=prologues[0];section=next(s for s in report['pe']['sections'] if s['file_offset']<=begin<s['file_offset']+s['raw_size']);shift=report['pe']['image_base']+section['rva']-section['file_offset']
decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);decoder.detail=True;instructions=[]
for i in decoder.disasm(data[begin:hi],begin+shift):
    operands=[]
    for op in i.operands:
        v=dict(type=op.type,size=op.size)
        if op.type==capstone.CS_OP_IMM:v['imm']=op.imm
        if op.type==capstone.CS_OP_REG:v['reg']=i.reg_name(op.reg)
        if op.type==capstone.CS_OP_MEM:v['mem']=dict(base=i.reg_name(op.mem.base),index=i.reg_name(op.mem.index),scale=op.mem.scale,disp=op.mem.disp,segment=i.reg_name(op.mem.segment))
        operands.append(v)
    instructions.append(dict(file_offset=i.address-shift,va=i.address,bytes=i.bytes.hex(),mnemonic=i.mnemonic,op_str=i.op_str,operands=operands))
    if i.mnemonic.startswith('ret'):break
assert instructions[-1]['mnemonic'].startswith('ret') and instructions[-1]['file_offset']<hi
result=dict(executable_sha256=report['sha256'],message_locator_windows=starts,merged_file_ranges=ranges,selected_window_sha256=hashlib.sha256(cache.read_bytes()).hexdigest(),disassembly_start_file_offset=begin,disassembly_end_file_offset=instructions[-1]['file_offset']+len(bytes.fromhex(instructions[-1]['bytes'])),image_base=report['pe']['image_base'],file_to_va_shift=shift,section=section,instructions=instructions,
            tool=dict(package_version=importlib.metadata.version('capstone'),binding_version=capstone.__version__,core_version=capstone.cs_version(),binding_file_sha256=hashlib.sha256(Path(capstone.__file__).read_bytes()).hexdigest()),code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),meaning='Static listing only; no instruction execution or full function/creator authorship proof.')
(HERE/'disassembly.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='instructions'},indent=2));print('instructions',len(instructions))
