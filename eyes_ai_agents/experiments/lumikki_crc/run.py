import binascii,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=ROOT/'experiments/installed_binary'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def crc(data):
    value=0xffffffff
    for byte in data:
        value^=byte<<24
        for _ in range(8):value=((value<<1)^(0x04c11db7 if value&0x80000000 else 0))&0xffffffff
    return value^0xffffffff
def claims():
    text=json.loads((P/'find.json').read_text());text=text if isinstance(text,str) else json.dumps(text)
    sections=text.split('--------------------------------------------------------------------------------');repository=next(s for s in sections if '(https://github.com/mvelzel/eye-vibe)' in s);catalogue=next(s for s in sections if '(https://reveng.sourceforge.io/crc-catalogue/17plus.htm)' in s)
    assert '0xacf68674' in repository and 'CRC-32/BZIP2' in repository and '0x5bfc21b9' in repository
    spec='width=32 poly=0x04c11db7 init=0xffffffff refin=false refout=false xorout=0xffffffff check=0xfc891918'
    assert spec in catalogue
    return {'primary_claim_section_sha256':hashlib.sha256(repository.encode()).hexdigest(),'parameter_section_sha256':hashlib.sha256(catalogue.encode()).hexdigest(),'confirmed_parameter_literal':spec}
def main():
    receipts=claims();hashes={s:{'hex_bytes':data.hex(),'byte_sha256':hashlib.sha256(data).hexdigest(),'bzip2_crc':crc(data),'iso_hdlc_crc':binascii.crc32(data)} for s,data in [('check',b'123456789'),('claim',b'lumikki')]}
    assert hashes['check']['bzip2_crc']==0xfc891918 and hashes['check']['iso_hdlc_crc']==0xcbf43926
    old=read(OLD/'extraction.json');audit=read(OLD/'audit.json');dis=read(OLD/'disassembly.json');assert audit['status']=='PASS_LOCAL_BINARY_TRACE' and audit['extraction_sha256']==sha(OLD/'extraction.json') and audit['code_sha256']==sha(OLD/'check.py') and old['disassembly_sha256']==sha(OLD/'disassembly.json')
    cache=(OLD/'selected_window.bin').read_bytes();lo,hi=dis['merged_file_ranges'][0];assert hi-lo==len(cache);shift=old['file_to_va_shift'];halves=[];logical=0;physical=set()
    for message in old['messages']:
        assert len(message['stores'])==2*len(message['pairs'])
        for w,pair in enumerate(message['pairs']):
            for h,value in enumerate(pair):
                store=message['stores'][2*w+h];assert store['slot']==h and store['value']==value
                raw=bytes.fromhex(store['bytes']);off=store['va']-shift;assert raw[:3]==bytes([0xc7,0x45,0xb4+4*h]) and int.from_bytes(raw[3:7],'little')==value and cache[off-lo:off-lo+7]==raw
                halves.append({'panel':message['name'],'word_index':w,'half':'low' if h==0 else 'high','value':value,'store_va':store['va'],'store_file_offset':off,'immediate_file_offset':off+3,'machine_immediate_hex':raw[3:7].hex()});logical+=1;physical.add(off)
    assert logical==300 and len(physical)==297 and old['word_pairs']==150
    matches={name:[h for h in halves if h['value']==hashes['claim'][field]] for name,field in [('bzip2','bzip2_crc'),('iso_hdlc','iso_hdlc_crc')]}
    first=old['messages'][0];assert first['name']=='E1';acc=0;count=0
    for token in first['decoded']['tokens']:
        proposal=acc*7+token+1
        if proposal*7>2**64-1:break
        acc=proposal;count+=1
    word=acc*7;assert word==first['pairs'][0][0]+(first['pairs'][0][1]<<32)
    report={'status':'EXACT_SOURCE_SELECTED_LITERAL_HASH_AND_STORAGE_MATCH','inputs':hashes,'matches':matches,'first_storage_word':{'panel':'E1','word_index':0,'low':word&0xffffffff,'high':word>>32,'word_hex':hex(word),'storage_token_interval':[0,count],'tokens':first['decoded']['tokens'][:count],'greedy_next_would_overflow':(acc*7+first['decoded']['tokens'][count]+1)*7>2**64-1},'logical_halves_checked':logical,'unique_store_instructions_checked':len(physical),'claim_receipts':receipts,'source_budget':{'exploratory_queries_before_freeze':2,'unique_url_opens_after_freeze':4,'rendered':2,'unknown_tool_failures':2,'cached_find_requests':2,'foreign_source_code_read':False},'coordinate_convention':'Cipherzero-based/headerinclusive/halfopen; storageword_index within panel,low/high32; machine/file offsets separately named.','bindings':{'producer_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'raw_glyph_sha256':sha(ROOT/'data/raw/messages.txt'),'old_extraction_sha256':sha(OLD/'extraction.json'),'old_audit_sha256':sha(OLD/'audit.json'),'old_disassembly_sha256':sha(OLD/'disassembly.json'),'old_cached_window_sha256':sha(OLD/'selected_window.bin'),'old_installed_executable_sha256':old['local_executable_sha256'],'sources':{name:sha(P/name) for name in ['open1.json','open2.json','find.json']}},'interpretation':'Literal match only; reverse-word-search budget unknown, no pvalue/intentional clue/language/plaintext/source/key/engine CRC claim.'}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'bzip2':hex(hashes['claim']['bzip2_crc']),'iso_hdlc':hex(hashes['claim']['iso_hdlc_crc']),'matches':matches,'word':report['first_storage_word']}))
if __name__=='__main__':main()
