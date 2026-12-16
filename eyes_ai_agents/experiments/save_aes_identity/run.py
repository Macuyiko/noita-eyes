import hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('bounded_cfg',P.parent/'save_buffer_transform/run.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def mul(a,b):
    out=0
    for _ in range(8):
        if b&1:out^=a
        a=((a<<1)^ (0x11b if a&128 else 0))&255;b>>=1
    return out
def power(a,n):
    out=1
    while n:
        if n&1:out=mul(out,a)
        a=mul(a,a);n>>=1
    return out
def sub(a):
    v=power(a,254) if a else 0
    return v^((v<<1)|(v>>7))&255^((v<<2)|(v>>6))&255^((v<<3)|(v>>5))&255^((v<<4)|(v>>4))&255^99
def xtime(a):return ((a<<1)^(27 if a&128 else 0))&255
def column(a):
    t=a[0]^a[1]^a[2]^a[3]
    return [a[i]^t^xtime(a[i]^a[(i+1)%4]) for i in range(4)]
def matrix(a):return [mul(2,a[i])^mul(3,a[(i+1)%4])^a[(i+2)%4]^a[(i+3)%4] for i in range(4)]
def main():
    source=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe');b=source.read_bytes();assert sha(b)=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd';m=h.h.pe(b);table={}
    for name,v,n in [('sbox',0xf08960,256),('rcon',0xf08954,11)]:
        off=h.h.offset(m,v);raw=b[off:off+n];path=P/(name+'.bin');assert not path.exists();path.write_bytes(raw);table[name]={'va':v,'file_offset':off,'bytes':n,'sha256':sha(raw),'hex':raw.hex()}
    expected=bytes(sub(i) for i in range(256));assert expected.hex()==table['sbox']['hex'];rc=[1]
    for _ in range(9):rc.append(xtime(rc[-1]))
    assert list(bytes.fromhex(table['rcon']['hex']))[1:]==rc;cases=0
    for pos in range(4):
        for v in range(256):a=[0]*4;a[pos]=v;assert column(a)==matrix(a);cases+=1
    basis=[]
    for bit in range(32):a=[(1<<bit)>>(8*i)&255 for i in range(4)];assert column(a)==matrix(a);basis.append({'input':a,'output':column(a)})
    old=P.parent/'save_buffer_transform/cache/0x42b100.bin';cached=old.read_bytes();helper=cached[0x110:0x310];(P/'mix_helper512.bin').write_bytes(helper);g=h.cfg(helper,0x42b210);assert not g['outside_edges'] and not g['pending_cap'] and not g['unknown_instructions'];names=['SecretsOfTheAllSeeing','ThreeEyesAreWatchingYou'];prefixes=[{'text':x,'prefix_ascii':x[:16],'prefix_hex':x[:16].encode().hex(),'prefix_sha256':sha(x[:16].encode())} for x in names]
    out={'status':'AES_TABLES_MATCH_WITH_ROUND_HELPER_ACQUIRED_FOR_SEMANTIC_AUDIT','source_path':str(source),'source_sha256':sha(b),'protocol_sha256':sha((P/'PROTOCOL.md').read_bytes()),'producer_sha256':sha(Path(__file__).read_bytes()),'cfg_helper_sha256':sha((P.parent/'save_buffer_transform/run.py').read_bytes()),'n149_report_sha256':sha((P.parent/'save_buffer_transform/report.json').read_bytes()),'n147_report_sha256':sha((P.parent/'eye_named_refs/report.json').read_bytes()),'corpus_sha256':sha((ROOT/'data/corpus.json').read_bytes()),'tables':table,'rcon_unused_zero_index':int(table['rcon']['hex'][:2],16),'mix_column_single_component_cases':cases,'basis':basis,'helper_cache_parent_sha256':sha(cached),'helper_cache_sha256':sha(helper),'helper_graph':g,'prefixes':prefixes,'reference_rendered_caches':{p.name:sha(p.read_bytes()) for p in sorted(P.glob('source_open_*.txt'))}}
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n');(P/'helper_listing.txt').write_text('\n'.join(hex(i['va'])+' '+i['bytes']+' '+i.get('mnemonic','?')+' '+i.get('operands','') for i in g['instructions'])+'\n');print(json.dumps({'sbox_sha256':table['sbox']['sha256'],'rcon_hex':table['rcon']['hex'],'column_cases':cases,'helper_instructions':len(g['instructions']),'prefixes':prefixes},indent=2))
if __name__=='__main__':main()
