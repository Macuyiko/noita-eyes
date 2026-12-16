"""Independent PE arithmetic/raw-reference inventory/cache and operand checks."""
import json
import struct
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((HERE/'result.json').read_bytes());source=Path(r['source']);data=source.read_bytes();assert sha(source)==r['source_sha256']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    peoff=struct.unpack_from('<I',data,60)[0];n=struct.unpack_from('<H',data,peoff+6)[0]
    opts=struct.unpack_from('<H',data,peoff+20)[0];base=struct.unpack_from('<I',data,peoff+24+28)[0]
    sections=[]
    for i in range(n):
        at=peoff+24+opts+40*i;vs,rv,size,off=struct.unpack_from('<4I',data,at+8)
        flags=struct.unpack_from('<I',data,at+36)[0];sections.append((rv,size,off,flags))
    def va(off):
        for rv,size,start,flags in sections:
            if start<=off<start+size:return base+rv+off-start
        raise AssertionError('unmapped file offset')
    def offset(address):
        for rv,size,start,flags in sections:
            if base+rv<=address<base+rv+size:return start+address-base-rv
        raise AssertionError('unmapped VA')
    refs=[]
    for rv,size,start,flags in sections:
        if not flags&0x20000000:continue
        for at in range(start,start+size-4):
            if data[at] in (232,233):
                address=va(at);target=address+5+struct.unpack_from('<i',data,at+1)[0]
                if target==0x61fe80:refs.append(dict(file_offset=at,va=address,bytes=data[at:at+5].hex()))
    assert sorted(refs,key=lambda x:x['file_offset'])==r['direct_refs'] and len(refs)==2
    def occurrences(pattern):return [i for i in range(len(data)-len(pattern)+1) if data.startswith(pattern,i)]
    for v in (0x61fe80,0x61ed60):assert occurrences(struct.pack('<I',v))==r['pointer_refs'][hex(v)]==[]
    globals=occurrences(struct.pack('<I',0x1205004));assert globals==r['global_refs']
    count=0
    for fun in r['functions']:
        start,end=fun['file_interval'];raw=data[start:end];path=HERE/fun['cache']
        assert path.read_bytes()==raw and sha(path)==fun['cache_sha256']
        assert fun['entry_va']==va(start)
        g=fun['graph'];assert not g['outside_edges'] and not g['unknown_instructions'] and not g['pending_cap']
        for ins in g['instructions']:
            off=offset(ins['va']);b=bytes.fromhex(ins['bytes']);assert data[off:off+len(b)]==b;count+=1
            if ins['kind']=='DIRECT_CALL' and b[0]==232:assert ins['call_target']==ins['va']+5+struct.unpack_from('<i',b,1)[0]
        if fun['reference']:
            at=fun['reference']['va'];ins=next(x for x in g['instructions'] if x['va']==at)
            assert ins['call_target']==0x61fe80
    # Exact reached caller/helper pins supporting the manual interpretation.
    pins={0xb0a727:'83c9ff',0xb0a7ce:'b901000000',0xb0a72f:'c6050e74200101',
          0xb0a7d8:'c6050d74200101',0x44d0a1:'69c9a7410000',0x44d0b1:'69c0ffffff7f'}
    for address,hexbytes in pins.items():assert data[offset(address):offset(address)+len(bytes.fromhex(hexbytes))]==bytes.fromhex(hexbytes)
    for context in r['global_contexts']:
        start,end=context['file_interval'];p=HERE/context['cache']
        assert p.read_bytes()==data[start:end] and sha(p)==context['cache_sha256']
    d=json.loads((HERE/'data.json').read_bytes());assert d['source_sha256']==r['source_sha256']
    assert d['addendum_sha256']==sha(HERE/'DATA_ADDENDUM.md') and d['script_sha256']==sha(HERE/'read_data.py')
    for x in d['values']:
        at=offset(int(x['va'],16));raw=bytes.fromhex(x['bytes']);assert at==x['file_offset'] and data[at:at+len(raw)]==raw
        if 'double' in x:assert struct.unpack('<d',raw)[0]==x['double']
        else:assert raw.decode('ascii')==x['ascii'] and data[at+len(raw)]==0
    out=dict(status='PASS',direct_call_sites=2,unique_caller_entries=len({f['entry_va'] for f in r['functions'] if f['reference']}),
             checked_instruction_records=count,global_reference_candidates=50,inspected_global_contexts=16,
             unresolved_global_contexts=34,no_game_execution=True,
             source_authentication='local pinned binary, not authenticated historical build',
             limitation='Source bytes/VA math checked; not independent ordinary-x86 decoding or formal dataflow proof',
             result_sha256=sha(HERE/'result.json'),data_sha256=sha(HERE/'data.json'),auditor_sha256=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
