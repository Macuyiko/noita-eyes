"""Preserve original unconditional status label; classify numeric/byte facts."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
original=P/'report.json';r=json.loads(original.read_text());assert r['status']=='EXACT_SOURCE_SELECTED_LITERAL_HASH_AND_STORAGE_MATCH' and r['matches']=={'bzip2':[],'iso_hdlc':[]}
crc=r['inputs']['claim']['bzip2_crc'];high=r['first_storage_word']['high'];assert crc!=high
old=json.loads((ROOT/'experiments/installed_binary/extraction.json').read_text());byte_matches=[]
for message in old['messages']:
    for w,pair in enumerate(message['pairs']):
        for h,value in enumerate(pair):
            if value.to_bytes(4,'little')==crc.to_bytes(4,'big'):
                store=message['stores'][2*w+h];byte_matches.append({'panel':message['name'],'word_index':w,'half':'low' if h==0 else 'high','stored_integer':value,'stored_immediate_bytes_hex':value.to_bytes(4,'little').hex(),'store_va':store['va'],'immediate_file_offset':store['va']-old['file_to_va_shift']+3})
corrected={**r,'status':'NUMERIC_CRC_CLAIM_MISMATCH_WITH_BYTE_ORDER_EQUALITY','original_record_sha256':sha(original),'original_unconditional_status_label_valid':False,'numeric_claim_reproduced':False,'byte_order_relation':{'crc_numeric_hex':hex(crc),'stored_integer_hex':hex(high),'crc_digest_big_endian_hex':crc.to_bytes(4,'big').hex(),'stored_immediate_little_endian_hex':high.to_bytes(4,'little').hex(),'matches_in_300_halves':byte_matches,'selection_scope':'Post-numeric-check serialization audit of already-computed CRC and existing300halves; no additional word/hash variant search, no rescue of numeric equality.'},'correction_code_sha256':sha(__file__)}
(P/'report_corrected.json').write_text(json.dumps(corrected,indent=2)+'\n');print(corrected['status'],byte_matches)
