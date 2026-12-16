import hashlib,importlib.util,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=ROOT/'experiments/local_installation'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def lex(text):
    # Tokens carry character spans; input is checked ASCII so these are byte spans.
    out=[];i=0
    while i<len(text):
        if text[i].isspace():i+=1;continue
        if text.startswith('--[[',i):
            end=text.find(']]',i+4);assert end>=0;i=end+2;continue
        if text.startswith('--',i):
            end=text.find('\n',i);i=len(text) if end<0 else end+1;continue
        start=i
        if text[i] in "\"'":
            quote=text[i];i+=1;value=''
            while i<len(text) and text[i]!=quote:
                if text[i]=='\\':
                    i+=1;assert i<len(text) and text[i] in '\\"\'nrt';value+={'n':'\n','r':'\r','t':'\t'}.get(text[i],text[i]);i+=1
                else:value+=text[i];i+=1
            assert i<len(text);i+=1;out.append(('string',value,start,i));continue
        match=re.match(r'[A-Za-z_][A-Za-z_0-9]*',text[i:])
        if match:i+=len(match.group());out.append(('identifier',match.group(),start,i));continue
        out.append(('punctuation',text[i],i,i+1));i+=1
    return out
def tables(text):
    tokens=lex(text);found=[]
    for i,token in enumerate(tokens):
        if token[:2]!=('identifier','gun_names') or [t[1] for t in tokens[i+1:i+3]]!=['=','{']:continue
        strings=[];j=i+3;need_value=True
        while tokens[j][1]!='}':
            t=tokens[j]
            if need_value:assert t[0]=='string';strings.append(t[1]);need_value=False
            else:assert t[1]==',';need_value=True
            j+=1
        assert strings;lo=token[2];hi=tokens[j][3];assert hi-lo<=16384
        refs=[]
        for match in re.finditer(r'\bgun_names\b',text):
            line=text.count('\n',0,match.start())+1;start=text.rfind('\n',0,match.start())+1;end=text.find('\n',match.end());end=len(text) if end<0 else end
            refs.append({'byte_offset':match.start(),'line':line,'text':text[start:end]})
        rank={value:index for index,value in enumerate(sorted(strings,key=str.casefold))};q=[rank[value] for value in strings]
        found.append({'span':[lo,hi],'line_start':text.count('\n',0,lo)+1,'strings':strings,'count':len(strings),'unique':len(set(strings)),'casefold_unique':len({s.casefold() for s in strings}),'casefold_rank_permutation':q,'rank_is_identity':q==list(range(len(strings))),'literal_sha256':hashlib.sha256(text[lo:hi].encode()).hexdigest(),'ordered_strings_sha256':digest(strings),'references':refs})
    return found
def main():
    inv=json.loads((OLD/'inventory.json').read_text());archive=Path(inv['archive_path']);assert sha(archive)==inv['archive_sha256'];data=archive.read_bytes()
    spec=importlib.util.spec_from_file_location('local_wak_reader',OLD/'wak_index.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);index=module.parse(data);assert index==json.loads((OLD/'index.json').read_text())
    candidates=[e for e in index['entries'] if e['name'].startswith('data/scripts/gun/procedural') and e['name'].endswith('.lua')];selected=candidates[:32];assert sum(e['size'] for e in selected)<=1048576
    records=[];scanned=[]
    for entry in selected:
        body=data[entry['offset']:entry['offset']+entry['size']];text=body.decode('ascii');scanned.append({**entry,'sha256':hashlib.sha256(body).hexdigest()});parsed=tables(text)
        if parsed:
            assert len(records)<8 and len(body)<=262144;file=f'member{len(records)}.lua.source.txt';(P/file).write_bytes(body);records.append({**entry,'sha256':hashlib.sha256(body).hexdigest(),'cache_file':file,'tables':parsed})
    report={'status':'BOUNDED_INSTALLED_WAND_TABLE_INSPECTION_COMPLETE','archive_sha256':sha(archive),'archive_path':str(archive),'archive_bytes':len(data),'archive_index_entries':len(index['entries']),'eligible_paths':len(candidates),'selected_paths':len(selected),'path_scope_complete':len(candidates)<=32,'selected_body_bytes':sum(e['size'] for e in selected),'scanned':scanned,'members':records,'table_instances':sum(len(m['tables']) for m in records),'distinct_ordered_lists':len({t['ordered_strings_sha256'] for m in records for t in m['tables']}),'bindings':{'producer_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'parser_sha256':sha(OLD/'wak_index.py'),'old_inventory_sha256':sha(OLD/'inventory.json'),'old_index_sha256':sha(OLD/'index.json'),'old_audit_sha256':sha(OLD/'audit.json'),'corpus_sha256':sha(ROOT/'data/corpus.json')},'actual_fits':0,'cipher_key':None,'meaning':'Installed source only, unsigned provenance; declared literal strings/order not Eyes key/creator clue/runtime behavior proof. Bounded path scope, not all game83entrytables.'}
    (P/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'eligible':len(candidates),'selected':len(selected),'scope_complete':report['path_scope_complete'],'tables':[(m['name'],[(t['count'],t['unique'],t['rank_is_identity'],t['strings']) for t in m['tables']]) for m in records]}))
if __name__=='__main__':main()
