import hashlib,json,struct
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def powers(n):
    p=1
    while p*7<=n:p*=7
    out=[]
    while p:out.append(n//p);n%=p;p//=7
    return out
def main():
    r=json.loads((H/'result.json').read_bytes())
    for p,h in r['hashes'].items():assert sha(R/p)==h
    executable=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe').read_bytes();assert hashlib.sha256(executable).hexdigest()==r['native_exe_sha256']
    # Independently map PE VA via section fields and bind exact source cache.
    pe=int.from_bytes(executable[60:64],'little');opt=pe+24;table=opt+int.from_bytes(executable[pe+20:pe+22],'little');base=int.from_bytes(executable[opt+28:opt+32],'little');sections=int.from_bytes(executable[pe+6:pe+8],'little')
    def offset(va):
        rv=va-base
        for i in range(sections):
            p=table+40*i;start=int.from_bytes(executable[p+12:p+16],'little');length=int.from_bytes(executable[p+16:p+20],'little');raw=int.from_bytes(executable[p+20:p+24],'little')
            if start<=rv<start+length:return raw+rv-start
        raise AssertionError('VA unmapped')
    helper=json.loads((H/'helper.json').read_bytes());cache=(H/'helper.bin').read_bytes();assert len(cache)==512 and executable[offset(0xdfdc80):offset(0xdfdc80)+512]==cache and helper['cache_sha256']==hashlib.sha256(cache).hexdigest()
    for ins in helper['instructions']:
        raw=bytes.fromhex(ins['bytes']);assert cache[ins['va']-0xdfdc80:ins['va']-0xdfdc80+len(raw)]==raw
    # Divisor-high==0 selects the two-DIV path. The denominator is literal7 at both calls.
    assert cache[:34].hex()=='53568b4424180bc075188b4c24148b44241033d2f7f18bd88b44240cf7f18bd3eb41'
    assert cache[0x63:0x68].hex()=='5e5bc21000'
    source={i['va']:i for i in r['decoder_listing']}
    for ins in source.values():
        raw=bytes.fromhex(ins['bytes']);assert executable[offset(ins['va']):offset(ins['va'])+len(raw)]==raw
    anchors={0x61fd2e:'83fa07',0x61fd31:'7679',0x61fd33:'6a00',0x61fd35:'6a07',0x61fd39:'e842df7d00',0x61fd42:'6a00',0x61fd44:'6a07',0x61fd4c:'e82fdf7d00',0x61fd5b:'8d04fd00000000',0x61fd62:'2bc7',0x61fd64:'2bc8',0x61fd66:'8d41ff',0x61fd9e:'85db',0x61fda4:'83fe07',0x61fda7:'7799'}
    assert all(source[va]['bytes']==value for va,value in anchors.items())
    for va in [0x61fd39,0x61fd4c]:
        b=bytes.fromhex(source[va]['bytes']);assert va+5+int.from_bytes(b[1:],'little',signed=True)==0xdfdc80
    old=json.loads((R/'experiments/supplied_hex_script/result.json').read_bytes());original={(p['name'],i):int(v,0) if isinstance(v,str) else v for p in old['records'] for i,v in enumerate(p['words'])};assert len(original)==150
    variants=0
    for rec in r['records']:
        w=original[rec['panel'],rec['word_index']];assert rec['word']==w
        d=powers(w);assert ''.join(map(str,d))==rec['base7'] and d[-1]==0 and all(1<=v<=6 for v in d[:-1]);expected=[v-1 for v in d[:-1]];assert rec['tokens']==expected
        assert rec['alternatives']==list(range(w,w+7))
        for low,v in enumerate(rec['alternatives']):
            assert v<2**64 and powers(v)==d[:-1]+[low] and [x-1 for x in powers(v)[:-1]]==expected
            # Two hardware32-bit divisions yield the mathematical unsigned64 quotient.
            hi=v>>32;lo=v&0xffffffff;qhi=hi//7;carry=hi%7;qlo=((carry<<32)|lo)//7;assert (qhi<<32)|qlo==v//7
            variants+=1
    assert variants==r['variant_count']==1050
    assert r['example']==dict(packed=140,packed_base7='260',packed_tokens=[1,5],unpadded=20,unpadded_base7='26',unpadded_tokens=[1],same_output_packed_integers=list(range(140,147)))
    for entry in r['small']:
        n=entry['n'];assert powers(n)==list(map(int,entry['base7']))
        expected=[] if n<=7 else [-1] if n==49 else [n//7-1]
        assert entry['tokens']==expected
    corpus=(R/'data/corpus.json').read_bytes();c=json.loads(corpus);assert sum(len(c['full'][n]) for n in c['names'])==1036
    out=dict(status='PASS',words=150,low_digit_variants=variants,small_values=50,helper_bytes=512,helper_unsigned64_divisor7_path_bound=True,decoder_anchors=len(anchors),result_sha256=sha(H/'result.json'),checker_sha256=sha(H/'check.py'))
    (H/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
