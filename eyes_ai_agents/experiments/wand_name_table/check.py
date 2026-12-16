"""Independent sequential WAK index reader and strict quoted-list verifier."""
import copy,hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=ROOT/'experiments/local_installation'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def verify_table(text,table):
    lo,hi=table['span'];literal=text[lo:hi];assert re.match(r'gun_names\s*=\s*\{',literal) and literal.endswith('}') and hashlib.sha256(literal.encode()).hexdigest()==table['literal_sha256']
    inside=literal[literal.index('{')+1:-1];quoted=list(re.finditer(r"'([^'\\]*)'|\"([^\"\\]*)\"",inside));values=[m.group(1) if m.group(1) is not None else m.group(2) for m in quoted];rest=re.sub(r"'[^'\\]*'|\"[^\"\\]*\"",'',inside);assert re.fullmatch(r'[\s,]*',rest)
    assert values==table['strings'] and len(values)==table['count'] and len(set(values))==table['unique'] and len({s.casefold() for s in values})==table['casefold_unique'] and digest(values)==table['ordered_strings_sha256']
    ranks=[sum(other.casefold()<word.casefold() for other in values) for word in values];assert table['casefold_rank_permutation']==ranks and table['rank_is_identity']==(ranks==list(range(len(values)))) and sorted(ranks)==list(range(len(values)))
    assert table['line_start']==text.count('\n',0,lo)+1
    references=list(re.finditer(r'\bgun_names\b',text));assert len(references)==len(table['references'])
    for match,stored in zip(references,table['references']):
        offset=match.start();start=text.rfind('\n',0,offset)+1;end=text.find('\n',match.end());end=len(text) if end<0 else end
        assert stored=={'byte_offset':offset,'line':text.count('\n',0,offset)+1,'text':text[start:end]}
    return values
def main():
    report=json.loads((P/'report.json').read_text());b=report['bindings'];assert b['producer_sha256']==sha(P/'run.py') and b['protocol_sha256']==sha(P/'PROTOCOL.md') and b['parser_sha256']==sha(OLD/'wak_index.py') and b['old_inventory_sha256']==sha(OLD/'inventory.json') and b['old_index_sha256']==sha(OLD/'index.json') and b['old_audit_sha256']==sha(OLD/'audit.json') and b['corpus_sha256']==sha(ROOT/'data/corpus.json')
    archive=Path(report['archive_path']);assert sha(archive)==report['archive_sha256'];index=json.loads((OLD/'index.json').read_text())
    with archive.open('rb') as f:
        def u32():
            raw=f.read(4);assert len(raw)==4;return int.from_bytes(raw,'little')
        version,count,word2,reserved=[u32() for _ in range(4)];assert [version,count,word2,reserved]==[index['version'],index['count'],index['header_word2'],index['reserved']]
        entries=[]
        for i in range(count):
            offset,size,length=[u32() for _ in range(3)];name=f.read(length).decode();entries.append({'index':i,'name':name,'offset':offset,'size':size})
        assert entries==index['entries'] and f.tell()==index['index_end'];eligible=[e for e in entries if e['name'].startswith('data/scripts/gun/procedural') and e['name'].endswith('.lua')];selected=eligible[:32]
        assert len(eligible)==report['eligible_paths']==60 and len(selected)==report['selected_paths']==32 and not report['path_scope_complete'] and sum(e['size'] for e in selected)==report['selected_body_bytes']==396249
        matched={};tables=0;summary=[]
        for entry,stored in zip(selected,report['scanned']):
            assert all(stored[k]==v for k,v in entry.items());f.seek(entry['offset']);body=f.read(entry['size']);assert hashlib.sha256(body).hexdigest()==stored['sha256'];text=body.decode('ascii')
            declarations=list(re.finditer(r'(?m)^[ \t]*(?:local[ \t]+)?gun_names\s*=\s*\{',text))
            if declarations:matched[entry['name']]=(entry,body,len(declarations))
        assert len(matched)==len(report['members'])==3
        for stored in report['members']:
            entry,body,declared=matched[stored['name']];assert all(stored[k]==v for k,v in entry.items()) and body==(P/stored['cache_file']).read_bytes() and sha(P/stored['cache_file'])==stored['sha256'] and declared==len(stored['tables']);text=body.decode('ascii')
            for table in stored['tables']:
                values=verify_table(text,table);tables+=1;assert len(values)==len(set(values))==83 and not table['rank_is_identity']
                use=list({r['line']:{'line':r['line'],'commented_line':r['text'].lstrip().startswith('--'),'text':r['text'].strip()} for r in table['references'] if 'Random(1, #gun_names)' in r['text']}.values())
                summary.append({'name':stored['name'],'table_line':table['line_start'],'count':83,'ordered_strings_sha256':table['ordered_strings_sha256'],'casefold_rank_is_identity':False,'textual_random_name_uses':use})
    assert tables==report['table_instances']==3 and len({s['ordered_strings_sha256'] for s in summary})==report['distinct_ordered_lists']==1 and report['actual_fits']==0 and report['cipher_key'] is None
    text=(P/report['members'][0]['cache_file']).read_text(encoding='ascii');table=report['members'][0]['tables'][0];damaged=0
    for which in range(3):
        bad=copy.deepcopy(table)
        if which==0:bad['strings'][0],bad['strings'][1]=bad['strings'][1],bad['strings'][0]
        elif which==1:bad['span'][0]+=1
        else:bad['casefold_rank_permutation'][0]=bad['casefold_rank_permutation'][1]
        try:verify_table(text,bad)
        except AssertionError:damaged+=1
    assert damaged==3
    out={'status':'PASS_INSTALLED_BOUNDED_83ENTRY_WAND_LIST_SOURCE','summary':summary,'independent_archive_index_entries':len(entries),'selected_members':32,'eligible_members':60,'uninspected_eligible_members':28,'selected_body_bytes':396249,'identical_distinct83entry_tables':3,'damage_cases':damaged,'report_sha256':sha(P/'report.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'scope':'Declared literal tables/direct textual use contexts only; no Lua execution/original chronology/full game inventory/Eyes-key inference.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
