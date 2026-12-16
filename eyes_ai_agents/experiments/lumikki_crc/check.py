"""Independent GF(2) division CRC and original-glyph/machine-byte audit."""
import copy,hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=ROOT/'experiments/installed_binary'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def polynomial_crc(data):
    # Remainder of init*x^(8len) + message*x^32 over GF(2), then final XOR.
    dividend=(0xffffffff<<(8*len(data)))^(int.from_bytes(data,'big')<<32);generator=(1<<32)|0x04c11db7
    while dividend.bit_length()>32:dividend^=generator<<(dividend.bit_length()-33)
    return dividend^0xffffffff
def reverse_bits(value,width):return int(f'{value:0{width}b}'[::-1],2)
def reflected_crc(data):return reverse_bits(polynomial_crc(bytes(reverse_bits(b,8) for b in data)),32)
def verify_claim(r):
    assert r['status']=='NUMERIC_CRC_CLAIM_MISMATCH_WITH_BYTE_ORDER_EQUALITY' and not r['numeric_claim_reproduced'] and not r['original_unconditional_status_label_valid']
    expected={'check':b'123456789','claim':b'lumikki'}
    for name,data in expected.items():
        item=r['inputs'][name];assert bytes.fromhex(item['hex_bytes'])==data and item['byte_sha256']==hashlib.sha256(data).hexdigest() and item['bzip2_crc']==polynomial_crc(data) and item['iso_hdlc_crc']==reflected_crc(data)
    assert r['inputs']['check']['bzip2_crc']==0xfc891918 and r['inputs']['check']['iso_hdlc_crc']==0xcbf43926
    crc=polynomial_crc(b'lumikki');high=r['first_storage_word']['high'];assert crc==0x7486f6ac and high==0xacf68674 and crc!=high and r['matches']=={'bzip2':[],'iso_hdlc':[]}
    relation=r['byte_order_relation'];assert relation['crc_numeric_hex']==hex(crc) and relation['stored_integer_hex']==hex(high) and relation['crc_digest_big_endian_hex']==crc.to_bytes(4,'big').hex()==high.to_bytes(4,'little').hex()==relation['stored_immediate_little_endian_hex']
def main():
    r=read(P/'report_corrected.json');verify_claim(r);original=read(P/'report.json');assert r['original_record_sha256']==sha(P/'report.json') and original['status']=='EXACT_SOURCE_SELECTED_LITERAL_HASH_AND_STORAGE_MATCH' and original['matches']=={'bzip2':[],'iso_hdlc':[]} and r['correction_code_sha256']==sha(P/'correct_record.py')
    b=r['bindings'];assert b['producer_sha256']==sha(P/'run.py') and b['protocol_sha256']==sha(P/'PROTOCOL.md') and b['corpus_sha256']==sha(ROOT/'data/corpus.json') and b['raw_glyph_sha256']==sha(ROOT/'data/raw/messages.txt')
    for field,path in [('old_extraction_sha256','extraction.json'),('old_audit_sha256','audit.json'),('old_disassembly_sha256','disassembly.json'),('old_cached_window_sha256','selected_window.bin')]:assert b[field]==sha(OLD/path)
    for name,value in b['sources'].items():assert value==sha(P/name)
    old=read(OLD/'extraction.json');audit=read(OLD/'audit.json');dis=read(OLD/'disassembly.json');assert audit['extraction_sha256']==sha(OLD/'extraction.json') and audit['code_sha256']==sha(OLD/'check.py') and old['local_executable_sha256']==b['old_installed_executable_sha256']==audit['executable_sha256']
    for name,value in old['code'].items():assert value==sha(OLD/name)
    cache=(OLD/'selected_window.bin').read_bytes();lo,hi=dis['merged_file_ranges'][0];assert len(cache)==hi-lo;shift=old['file_to_va_shift'];count=0;unique=set();hits=[];numeric_hits={'bzip2':[],'iso_hdlc':[]};crc=polynomial_crc(b'lumikki')
    for m in old['messages']:
        for w,pair in enumerate(m['pairs']):
            for h,value in enumerate(pair):
                s=m['stores'][2*w+h];off=s['va']-shift;machine=cache[off-lo:off-lo+7];assert machine[:3]==bytes([0xc7,0x45,0xb4+4*h]) and int.from_bytes(machine[3:],'little')==value==s['value'] and machine.hex()==s['bytes']
                assert value not in (crc,reflected_crc(b'lumikki'));count+=1;unique.add(off)
                if machine[3:]==crc.to_bytes(4,'big'):hits.append({'panel':m['name'],'word_index':w,'half':'low' if h==0 else 'high','stored_integer':value,'stored_immediate_bytes_hex':machine[3:].hex(),'store_va':s['va'],'immediate_file_offset':off+3})
    assert count==r['logical_halves_checked']==300 and len(unique)==r['unique_store_instructions_checked']==297 and hits==r['byte_order_relation']['matches_in_300_halves'] and len(hits)==1 and hits[0]['panel']=='E1' and hits[0]['word_index']==0 and hits[0]['half']=='high'
    # Read only the numbered original E1glyph block; row terminator5 is included.
    text=(ROOT/'data/raw/messages.txt').read_text(encoding='utf8');match=re.search(r'^Message 0 \(East 1\)\r?\n((?:[0-4]+5\r?\n)+)',text,re.M);assert match
    tokens=[int(c) for c in match.group(1) if c in '012345'];first=r['first_storage_word'];valid=[]
    for length in range(1,len(tokens)+1):
        value=int(''.join(str(v+1) for v in tokens[:length])+'0',7)
        if value<1<<64:valid.append((length,value))
    length,value=valid[-1];assert length==22 and first['storage_token_interval']==[0,length] and first['tokens']==tokens[:length] and first['word_hex']==hex(value) and first['low']==value&0xffffffff and first['high']==value>>32 and first['greedy_next_would_overflow']
    # Decode the actual word back into exactly those visible storage tokens.
    assert value%7==0;digits=[];number=value//7
    while number:number,d=divmod(number,7);digits.append(d-1)
    assert digits[::-1]==tokens[:length] and value==old['messages'][0]['pairs'][0][0]+(old['messages'][0]['pairs'][0][1]<<32)
    rejected=0
    for which in range(3):
        bad=copy.deepcopy(r)
        if which==0:bad['inputs']['claim']['hex_bytes']=b'mumikki'.hex()
        elif which==1:bad['first_storage_word']['high']^=1
        else:bad['byte_order_relation']['stored_immediate_little_endian_hex']=crc.to_bytes(4,'little').hex()
        try:verify_claim(bad)
        except AssertionError:rejected+=1
    assert rejected==3
    out={'status':'PASS_NUMERIC_MISMATCH_AND_UNIQUE_BYTE_ORDER_MATCH','bzip2_numeric_hex':hex(crc),'stored_high_numeric_hex':hex(value>>32),'matching_immediate_bytes_hex':crc.to_bytes(4,'big').hex(),'standard_reflected_hex':hex(reflected_crc(b'lumikki')),'logical_halves_checked':count,'physical_stores_checked':len(unique),'byte_matches':hits,'greedy_storage_token_count':length,'damage_cases':rejected,'original_bad_status_preserved':True,'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'corrected_report_sha256':sha(P/'report_corrected.json'),'original_report_sha256':sha(P/'report.json')}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
