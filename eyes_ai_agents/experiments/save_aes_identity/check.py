import copy,hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_cfg',P.parent/'save_buffer_transform/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def gf(a,b):
    polynomial=0
    for i in range(8):
        if b>>i&1:polynomial^=a<<i
    for i in range(14,7,-1):
        if polynomial>>i&1:polynomial^=0x11b<<(i-8)
    return polynomial
def sbox():
    result=[]
    for x in range(256):
        inverse=0 if x==0 else next(y for y in range(1,256) if gf(x,y)==1);bits=[]
        for i in range(8):bits.append(((inverse>>i)^(inverse>>((i+4)%8))^(inverse>>((i+5)%8))^(inverse>>((i+6)%8))^(inverse>>((i+7)%8))^(99>>i))&1)
        result.append(sum(v<<i for i,v in enumerate(bits)))
    return bytes(result)
def validate(r,s,rc,helper):
    assert s==sbox() and len(rc)==11 and rc[0]==r['rcon_unused_zero_index']==141;value=1
    for i in range(1,11):assert rc[i]==value;value=gf(value,2)
    assert s.hex()==r['tables']['sbox']['hex'] and rc.hex()==r['tables']['rcon']['hex'];h.graph(r['helper_graph'],helper,0x42b210)
    # Literal bindings supporting manual source-level derivation in SEMANTICS.md.
    ins={i['va']:i for i in r['helper_graph']['instructions']}
    checks={0x42b216:('83c102','add','ecx, 2'),0x42b219:('be04000000','mov','esi, 4'),0x42b233:('b41b','mov','ah, 0x1b'),0x42b24a:('02d2','add','dl, dl'),0x42b24c:('c0e807','shr','al, 7'),0x42b24f:('f6ec','imul','ah'),0x42b25f:('8841fa','mov','byte ptr [ecx - 6], al'),0x42b276:('8841fb','mov','byte ptr [ecx - 5], al'),0x42b290:('8841fc','mov','byte ptr [ecx - 4], al'),0x42b2a3:('8841fd','mov','byte ptr [ecx - 3], al'),0x42b2a6:('4e','dec','esi'),0x42b2b2:('c3','ret','')}
    for at,(raw,mnemonic,operands) in checks.items():assert (ins[at]['bytes'],ins[at]['mnemonic'],ins[at]['operands'])==(raw,mnemonic,operands)
    matrix=[[2,3,1,1],[1,2,3,1],[1,1,2,3],[3,1,1,2]]
    def standard(a):return [gf(row[0],a[0])^gf(row[1],a[1])^gf(row[2],a[2])^gf(row[3],a[3]) for row in matrix]
    def expression(a):
        total=a[0]^a[1]^a[2]^a[3];out=[]
        for i in range(4):v=a[i]^a[(i+1)%4];twice=((v&127)<<1)^((v>>7)*27);out.append(a[i]^total^twice)
        return out
    count=0
    for slot in range(4):
        for x in range(256):a=[x if i==slot else 0 for i in range(4)];assert standard(a)==expression(a);count+=1
    assert count==r['mix_column_single_component_cases']==1024
    for bit,basis in enumerate(r['basis']):
        a=[(1 if bit//8==i else 0)<<(bit%8) for i in range(4)];assert basis=={'input':a,'output':standard(a)} and standard(a)==expression(a)
    assert len(r['basis'])==32;return len(checks)
def main():
    r=json.loads((P/'report.json').read_text());assert r['producer_sha256']==sha(P/'run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['cfg_helper_sha256']==sha(P.parent/'save_buffer_transform/run.py') and r['n149_report_sha256']==sha(P.parent/'save_buffer_transform/report.json') and r['n147_report_sha256']==sha(P.parent/'eye_named_refs/report.json') and r['corpus_sha256']==sha(ROOT/'data/corpus.json')
    b=Path(r['source_path']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['source_sha256'];m=h.h.metadata(b)
    for name,va,n in [('sbox',0xf08960,256),('rcon',0xf08954,11)]:
        desc=r['tables'][name];off=h.h.physical(m,va);raw=(P/(name+'.bin')).read_bytes();assert desc=={'va':va,'file_offset':off,'bytes':n,'sha256':hashlib.sha256(raw).hexdigest(),'hex':raw.hex()} and raw==b[off:off+n]
    parent=(P.parent/'save_buffer_transform/cache/0x42b100.bin').read_bytes();helper=(P/'mix_helper512.bin').read_bytes();assert hashlib.sha256(parent).hexdigest()==r['helper_cache_parent_sha256'] and helper==parent[272:784] and hashlib.sha256(helper).hexdigest()==r['helper_cache_sha256'];bindings=validate(r,(P/'sbox.bin').read_bytes(),(P/'rcon.bin').read_bytes(),helper)
    old=json.loads((P.parent/'eye_named_refs/report.json').read_text());names=old['images'][0]['names'];expected=['SecretsOfTheAllSeeing','ThreeEyesAreWatchingYou']
    for text,prefix in zip(expected,r['prefixes']):
        occ=next(n for n in names if n['name']==text)['occurrences'];assert len(occ)==1;off=occ[0]['string_file_offset'];assert b[off:off+len(text)+1]==text.encode()+b'\0';s=text[:16].encode();assert prefix=={'text':text,'prefix_ascii':s.decode(),'prefix_hex':s.hex(),'prefix_sha256':hashlib.sha256(s).hexdigest()}
    assert r['reference_rendered_caches']=={p.name:sha(p) for p in sorted(P.glob('source_open_*.txt'))};find_caches={p.name:sha(p) for p in sorted(P.glob('source_find_*.txt'))};assert len(find_caches)==8 and len(r['reference_rendered_caches'])==9
    source=''.join(p.read_text(encoding='utf8') for p in sorted(P.glob('source_find_*.txt')));assert 'FIPS.197-upd1.pdf' in source and 'nistspecialpublication800-38a.pdf' in source and 'MIXCOLUMNS' in source and 'CTR Encryption' in source
    damages=0
    for mode in range(3):
        s=bytearray((P/'sbox.bin').read_bytes());rc=bytearray((P/'rcon.bin').read_bytes());bad=copy.deepcopy(r)
        if mode==0:s[83]^=1
        elif mode==1:bad['helper_graph']['instructions'][0]['bytes']='90'
        else:rc[1]^=1
        try:validate(bad,bytes(s),bytes(rc),helper)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'PASS_STATIC_AES128_CTR_IDENTITY_EVIDENCE','table_bytes':267,'sbox_entries':256,'used_rcon_entries':10,'helper_instruction_records':len(r['helper_graph']['instructions']),'helper_literal_bindings':bindings,'single_component_column_cases':1024,'column_basis_cases':32,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(Path(__file__)),'semantic_review_sha256':sha(P/'SEMANTICS.md'),'independent_cfg_checker_sha256':sha(P.parent/'save_buffer_transform/check.py'),'reference_find_caches':find_caches,'scope':'Static identity supported by full tables, source/manual semantic derivation and independent mathematical/byte checks; not formal machine-code equivalence, runtime/save roundtrip certification or Eyes link.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='reference_find_caches'}))
if __name__=='__main__':main()
