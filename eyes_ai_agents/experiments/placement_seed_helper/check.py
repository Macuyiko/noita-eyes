"""Byte/address audit and integer proof checks; no native/game code execution."""
import hashlib,json,math,struct
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_text());b=Path(r['source']).read_bytes()
assert sha(b)==r['source_sha256']=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'
for key,path in [('corpus_sha256',R/'data/corpus.json'),('prior_sha256',R/'experiments/eyes_placement/report.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md'),('scalar_amendment_sha256',P/'SCALAR_AMENDMENT.md'),('initial_result_sha256',P/'result_initial_operand_metadata.json'),('initial_code_sha256',P/'run_initial_operand_metadata.py')]:assert sha(path.read_bytes())==r[key]
assert r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,json.loads((R/'data/corpus.json').read_text())['full'].values()))==1036
initial=json.loads((P/'result_initial_operand_metadata.json').read_text());assert initial['code_sha256']==r['initial_code_sha256']
assert initial['graph']==r['graph'] and len(initial['scalars'])==1
pe=int.from_bytes(b[60:64],'little');assert b[pe:pe+4]==b'PE\0\0';base=int.from_bytes(b[pe+52:pe+56],'little');assert base==r['image_base']
table=pe+24+int.from_bytes(b[pe+20:pe+22],'little');assert len(r['sections'])==int.from_bytes(b[pe+6:pe+8],'little')
for i,s in enumerate(r['sections']):
    at=table+40*i
    for key,delta in [('rva',12),('size',16),('offset',20),('flags',36)]:assert s[key]==int.from_bytes(b[at+delta:at+delta+4],'little')
def offset(va):
    return next(s['offset']+va-base-s['rva'] for s in r['sections'] if base+s['rva']<=va<base+s['rva']+s['size'])
call=r['caller'];at=offset(call['va']);assert at==call['file_offset']
assert b[at:at+5].hex()==call['bytes']=='e826d1e2ff'
assert call['va']+5+int.from_bytes(b[at+1:at+5],'little',signed=True)==call['target']==0x44d070
graph=r['graph'];assert graph['entry']==0x44d070 and not graph['calls'] and not graph['unknown'] and len(graph['instructions'])==33
expected='558bec83e4f851660f28c1660f2f05983d0501568bf17208f20f590568390501f20f2cc8b85f0b4e83f20f1106f7e903d169c9a7410000c1fa108bc2c1e81f03c269c0ffffff7f2bc885c97f0681c1ffffff7f660f6ec18bc6f30fe6c0f20f11065e8be55dc3'
assert b[offset(0x44d070):offset(0x44d070)+len(bytes.fromhex(expected))].hex()==expected
assert ''.join(i['bytes'] for i in graph['instructions'])==expected
next_va=graph['entry'];edges=[]
for ins in graph['instructions']:
    assert ins['va']==next_va and ins['file_offset']==offset(ins['va'])
    data=bytes.fromhex(ins['bytes']);assert b[ins['file_offset']:ins['file_offset']+len(data)]==data;next_va+=len(data)
    if data[0] in [0x72,0x7f]:edges.append([ins['va'],ins['va']+2+int.from_bytes(data[1:2],'little',signed=True),'branch'])
    if data[0]!=0xc3:edges.append([ins['va'],next_va,'fallthrough'])
assert sorted(edges)==sorted(graph['edges'])
scalars=r['scalars']+r['caller_conversion_table'];assert len(scalars)==4<=r['scalar_read_cap']==16
values={}
for scalar in scalars:
    at=offset(scalar['va']);assert at==scalar['file_offset'] and scalar['size']==8
    assert b[at:at+8].hex()==scalar['bytes'];value=struct.unpack_from('<d',b,at)[0];assert value==scalar['float64'];values[scalar['va']]=value
assert values=={0x1053d98:2147483647.0,0x1053968:0.5,0x1054630:0.0,0x1054638:4294967296.0}
prior=json.loads((R/'experiments/eyes_placement/report.json').read_text())
caller_window=[i for i in prior['contexts'][0]['graph']['instructions'] if 0x61ff24<=i['va']<=0x61ff45]
assert caller_window[0]['bytes']=='a104502001' and any(i['bytes']=='35e0c74b0e' for i in caller_window)
for ins in caller_window:assert b[offset(ins['va']):offset(ins['va'])+len(bytes.fromhex(ins['bytes']))].hex()==ins['bytes']

# Magic signed multiply/add/shift quotient is exact n//127773 for0<=n<=M.
# C=ceil(2^48/D), E=C*D-2^48 and M*E<2^48 make its upward approximation too
# small to cross even the closest quotient boundary at remainder D-1.
M=(1<<31)-1;D=127773;C=0x834e0b5f;E=C*D-(1<<48)
assert C==((1<<48)+D-1)//D and 0<E<D and M*E<(1<<48)
assert 16807*D==M-2836
assert (C*M)//(1<<32)<(1<<31)
assert -M < -2836*(M//D) and 16807*(D-1)<M
def signed32(n):return (n+(1<<31))%(1<<32)-(1<<31)
def assembly_integer(n):
    high=(signed32(C)*n)>>32;edx=signed32(high+n);edx>>=16
    quotient=edx+((edx&0xffffffff)>>31)
    value=signed32(signed32(n*16807)-signed32(quotient*M))
    if value<=0:value=signed32(value+M)
    return quotient,value
cases={0,1,M-1,M}
for q in range(M//D+1):
    for remainder in [0,1,D-2,D-1]:
        n=q*D+remainder
        if n<=M:cases.add(n)
for n in cases:
    q,value=assembly_integer(n);assert q==n//D
    assert value==((16807*n-1)%M)+1
# Exact-double arithmetic for the inspected caller's unsigned32-bit domain.
inputs=[0,1,M-1,M,M+1,(1<<32)-2,(1<<32)-1];examples=[]
for u in inputs:
    signed=signed32(u);converted=float(signed)+values[0x1054630+8*(u>>31)];assert converted==float(u)
    scaled=converted*0.5 if converted>=M else converted;n=math.trunc(scaled);assert 0<=n<=M
    examples.append(dict(unsigned_argument=u,truncated_seed=n,state=assembly_integer(n)[1]))
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),source_sha256=r['source_sha256'],instructions=33,calls=0,unknown_edges=0,helper_scalars=2,caller_conversion_entries=2,quotient_proof=dict(D=D,C=C,E=E,max_n=M,inequality=M*E,bound=1<<48),quotient_boundary_checks=len(cases),argument_examples=examples,scope='Source bytes/control-flow/scalars and arithmetic checks only. Manual semantics for this known instruction sequence; no independent general x86 decoder or game execution, global identity unknown.')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='argument_examples'}))
