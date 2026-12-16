"""Static foreign-source/context receipts; no foreign module import/execution."""
import ast,copy,hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cache(i):
    x=json.loads((P/f'open{i}.json').read_text());return x if isinstance(x,str) else json.dumps(x,ensure_ascii=False)
URL='https://raw.githubusercontent.com/mvelzel/eye-vibe/main/scripts/audit_lumikki_hash.py'
def extract():
    sections=cache(2).split('--------------------------------------------------------------------------------');section=next(s for s in sections if f'({URL})' in s);lines=re.findall(r'^L(\d+): ?(.*)$',section,re.M);assert [int(i) for i,line in lines]==list(range(130));return '\n'.join(line for i,line in lines)+'\n'
def static_audit(source):
    tree=ast.parse(source);assigns={n.targets[0].id:n.value for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
    assert ast.literal_eval(assigns['TARGET'])==0xacf68674;models=assigns['CRC_MODELS'];assert isinstance(models,ast.Dict);keys=[ast.literal_eval(k) for k in models.keys];assert len(keys)==8
    call=models.values[keys.index('CRC-32/BZIP2')].body;assert isinstance(call,ast.Call) and call.func.id=='crc32_direct' and [ast.literal_eval(a) for a in call.args[1:]]==[0x04c11db7,0xffffffff,0xffffffff]
    funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)};choices={n.targets[0].id:ast.literal_eval(n.value) for n in funcs['candidate_bytes'].body if isinstance(n,ast.Assign)}
    assert len(choices['spellings'])==9 and len(choices['encodings'])==5 and len(choices['suffixes'])==4
    expected=ast.dump(ast.parse('value == TARGET or value.to_bytes(4, "big")[::-1] == TARGET.to_bytes(4, "big")',mode='eval').body)
    conditions=[n.test for n in ast.walk(funcs['main']) if isinstance(n,ast.If)];assert expected in [ast.dump(t) for t in conditions]
    assert 'for algorithm in hashlib.algorithms_guaranteed:' in source and 'if target in digest or target[::-1] in digest:' in source
    # Local evaluation of this ONE selected known value, never source functions.
    value=0x7486f6ac;target=0xacf68674
    return {'code_lines':130,'target_hex':hex(target),'CRC_models':keys,'spelling_count':9,'encoding_count':5,'suffix_count':4,'nominal_candidate_descriptors':180,'nominal_CRC_model_fixture_pairs':1440,'accepts_integer_or_byte_reverse':True,'selected_literal_integer_branch':value==target,'selected_literal_reverse_branch':value.to_bytes(4,'big')[::-1]==target.to_bytes(4,'big'),'other_digest_chunk_search_present_not_replayed':True}
def main():
    source=extract();(P/'audit_lumikki_hash.source.txt').write_text(source,encoding='utf8');result=static_audit(source);user=json.loads((P/'discord_user_excerpt.json').read_text());assert not user['independently_read_via_tool'] and len(user['messages'])==4
    assert 'kotus-sanalista' in user['messages'][0]['text'] and 'got no hits' in user['messages'][0]['text'] and 'First I just googled the acf68674' in user['messages'][3]['text']
    so=cache(4);assert '(https://stackoverflow.com/questions/50842434/crc32-in-python-vs-crc32b)' in so and 'crc = (crc << 1) ^ 0x04c11db7 if crc & 0x80000000 else crc << 1' in so and 'print(hex(crc))' in so and 'PHP crc32 output is in reverse byte order' in so
    php=cache(5);assert '(https://www.php.net/manual/en/function.hash-file.php)' in php and '### User Contributed Notes' in php and 'php will output 181989fc' in php and 'fc891918' in php
    damaged=0
    for replacement in [('TARGET = 0xACF68674','TARGET = 0x7486F6AC'),('0x04C11DB7, 0xFFFFFFFF, 0xFFFFFFFF','0x04C11DB7, 0, 0xFFFFFFFF'),('value == TARGET or value.to_bytes(4, "big")[::-1] == TARGET.to_bytes(4, "big")','value == TARGET')]:
        assert replacement[0] in source
        try:static_audit(source.replace(*replacement,1))
        except AssertionError:damaged+=1
    assert damaged==3
    report={'status':'SERIALIZATION_RESOLVED_AND_USER_SUPPLIED_DISCOVERY_PATH_RECORDED','static_source_audit':result,'original_discovery':{'source':'user-pasted Discord excerpt, not independent tool authentication','reported_speaker':'Stat_Quo','reported_display_dates':['3/25/22','3/26/22'],'reported_method':'Google selected hex acf68674 -> unspecified reverse hash database result lumikki -> later Kotus dictionary scan reported no hits','reverse_database_name':None,'original_database_word_variant_count':None,'dictionary_version_encoding_comparison_code':None,'specific_stackoverflow_answer_used':None,'fresh_predictive_decoder_or_plaintext':None},'interpretation':'New primary script explicitly accepts reversed bytes; N142numeric-vs-byte distinction stands, not evidence foreign code overlooked endianness. Original dictionary negative cannot be independently interpreted without its script/wordlist/encoding/comparison convention. Do not assert endian bug caused it.','user_excerpt_sha256':sha(P/'discord_user_excerpt.json'),'normalized_source_sha256':sha(P/'audit_lumikki_hash.source.txt'),'N142_audit_sha256':sha(ROOT/'experiments/lumikki_crc/audit.json'),'sources':{f'open{i}.json':sha(P/f'open{i}.json') for i in range(1,6)},'budget':{'queries':4,'unique_url_opens':6,'cached_expanded_raw_read':1,'foreign_code_executed':False,'remote_contacts':0},'unknown_requests':['Discord original tool access failed','wiki.gg403'],'damaged_source_cases_rejected':damaged,'protocol_sha256':sha(P/'PROTOCOL.md'),'code_sha256':sha(__file__),'corpus_sha256':sha(ROOT/'data/corpus.json')}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'static_source':result,'damages':damaged}))
if __name__=='__main__':main()
