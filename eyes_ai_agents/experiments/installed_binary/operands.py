"""Static operand collection for a finite compare-chain and shared append tail.

No general interpreter, native call, source-value import or guessed constants.
Only immediate MOVs to the two observed stack fields are accepted; conditional
case boundaries and unconditional shared-tail edges come from decoded operands.
"""
from collections import Counter
import capstone
def listing(data,base):
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True;out=[]
    for i in cs.disasm(data,base):
        operands=[]
        for op in i.operands:
            v=dict(type=op.type,size=op.size)
            if op.type==capstone.CS_OP_IMM:v['imm']=op.imm
            if op.type==capstone.CS_OP_REG:v['reg']=i.reg_name(op.reg)
            if op.type==capstone.CS_OP_MEM:v['mem']=dict(base=i.reg_name(op.mem.base),index=i.reg_name(op.mem.index),scale=op.mem.scale,disp=op.mem.disp,segment=i.reg_name(op.mem.segment))
            operands.append(v)
        out.append(dict(va=i.address,bytes=i.bytes.hex(),mnemonic=i.mnemonic,op_str=i.op_str,operands=operands))
    return out
def case_value(i):
    o=i['operands']
    if i['mnemonic']=='test' and len(o)==2 and all(x.get('reg')=='eax' for x in o):return 0
    if i['mnemonic']=='cmp' and len(o)==2 and o[0].get('reg')=='eax' and 'imm' in o[1]:return o[1]['imm']
    return None
def collect(instructions):
    lookup={i['va']:n for n,i in enumerate(instructions)};chains=[]
    for start,i in enumerate(instructions[:-1]):
        if case_value(i)!=0 or i['mnemonic']!='test':continue
        chain=[];at=start;expected=0
        while at+1<len(instructions):
            condition=instructions[at];branch=instructions[at+1]
            if case_value(condition)!=expected or branch['mnemonic']!='jne':break
            target=branch['operands'][0]['imm'];assert target in lookup and target>branch['va']
            chain.append(dict(case=expected,condition_va=condition['va'],branch_va=branch['va'],body_va=instructions[at+2]['va'],next_va=target));at=lookup[target];expected+=1
        if len(chain)>=2:chains.append(chain)
    assert len(chains)==1,'ambiguous/no finite case chain';chain=chains[0];end=chain[-1]['next_va']
    calls=Counter(i['operands'][0]['imm'] for i in instructions if chain[0]['body_va']<=i['va']<end and i['mnemonic']=='call' and 'imm' in i['operands'][0]);assert calls
    target,count=calls.most_common(1)[0];assert count>=len(chain)
    result=[]
    for case in chain:
        at=lookup[case['body_va']];fields={};pairs=[];stores=[];append=[];visited=set()
        while instructions[at]['va']!=end:
            i=instructions[at];assert i['va'] not in visited and i['va']<end;visited.add(i['va']);o=i['operands']
            if i['mnemonic']=='mov' and len(o)==2 and o[0].get('mem',{}).get('base')=='ebp' and o[0]['mem']['disp'] in (-76,-72):
                assert o[0]['size']==4 and not o[0]['mem']['index'] and not o[0]['mem']['segment'] and 'imm' in o[1]
                slot=0 if o[0]['mem']['disp']==-76 else 1;assert slot not in fields
                fields[slot]=o[1]['imm']&0xffffffff;stores.append(dict(va=i['va'],slot=slot,value=fields[slot],bytes=i['bytes']))
            if i['mnemonic']=='call':
                assert o[0].get('imm')==target and set(fields)=={0,1}
                pairs.append([fields[0],fields[1]]);append.append(i['va']);fields={}
            if i['mnemonic']=='jmp':
                destination=o[0]['imm'];assert destination in lookup and destination>i['va'];at=lookup[destination];continue
            assert not (i['mnemonic'].startswith('j') and i['mnemonic']!='jmp'),'unexpected conditional in constant block'
            at+=1;assert at<len(instructions)
        assert not fields and pairs
        result.append(dict(**case,pairs=pairs,stores=stores,append_call_vas=append,visited_instruction_count=len(visited)))
    return dict(cases=result,common_append_target_va=target,linear_append_sites=count,constructor_end_va=end)
