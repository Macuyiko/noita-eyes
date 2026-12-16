import hashlib,json,random,struct
from pathlib import Path
import operands
HERE=Path(__file__).resolve().parent;rng=random.Random(115001)
def fixture(tables):
    # Assemble synthetic compare-chain byte fixtures; never run them.
    data=bytearray(b'\x55\x8b\xec\x8b\x45\x08');labels={};patches=[];calltarget=0x80000
    def relative(op,target):
        data.extend(op);where=len(data);data.extend(b'\0'*4);patches.append((where,target))
    for case,table in enumerate(tables):
        labels[f'case{case}']=len(data);data.extend(b'\x85\xc0' if case==0 else b'\x83\xf8'+bytes([case]));relative(b'\x0f\x85',f'case{case+1}' if case+1<len(tables) else 'end')
        for j,(low,high) in enumerate(table):
            data.extend(b'\xc7\x45\xb4'+struct.pack('<I',low))
            if j==len(table)-1 and high==0:relative(b'\xe9','tailzero')
            else:
                data.extend(b'\xc7\x45\xb8'+struct.pack('<I',high))
                if j==len(table)-1:relative(b'\xe9','tailcall')
                else:relative(b'\xe8',calltarget)
    labels['tailzero']=len(data);data.extend(b'\xc7\x45\xb8\0\0\0\0');labels['tailcall']=len(data);relative(b'\xe8',calltarget);labels['end']=len(data);data.extend(b'\x5d\xc3')
    for where,target in patches:
        destination=labels[target] if isinstance(target,str) else target;data[where:where+4]=struct.pack('<i',destination-(where+4))
    return bytes(data)
total=0;negative=0
for trial in range(64):
    tables=[]
    for case in range(9):
        table=[[rng.getrandbits(32),rng.getrandbits(32)] for _ in range(rng.randrange(2,21))]
        if case%2:table[-1][1]=0
        tables.append(table)
    binary=fixture(tables);result=operands.collect(operands.listing(binary,0));assert [c['pairs'] for c in result['cases']]==tables;total+=sum(map(len,tables))
    # Independent C7disp8/imm32 verification of every collected MOV operand.
    for case in result['cases']:
        for store in case['stores']:
            b=binary[store['va']:store['va']+7];assert b[:2]==b'\xc7\x45' and b[2]==[0xb4,0xb8][store['slot']]
            assert int.from_bytes(b[3:7],'little')==store['value']
    for damaged in [binary[:20],binary[:-8]]:
        try:operands.collect(operands.listing(damaged,0))
        except (AssertionError,IndexError,KeyError):negative+=1
        else:raise AssertionError('Accepted incomplete fixture')
report=dict(status='PASS',full9case_fixtures=64,extracted_pairs=total,truncated_negative_fixtures=negative,scope='Synthetic static MOV/case/shared-tail extraction and independent raw immediate checks; no game instruction execution.',hashes={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['PROTOCOL.md','operands.py','preflight.py']})
(HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
