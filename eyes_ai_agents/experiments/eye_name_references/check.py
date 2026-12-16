"""Independent exactname/pointer/window/operand/context audit; no disassembler."""
import copy,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def u(b,a,n=4):return int.from_bytes(b[a:a+n],'little')
def address(m,at):
    s=next(s for s in m['sections'] if s['file_offset']<=at<s['file_offset']+s['size']);return m['image_base']+s['rva']+at-s['file_offset']
def offset(m,va):
    for s in m['sections']:
        if m['image_base']+s['rva']<=va<m['image_base']+s['rva']+s['size']:return s['file_offset']+va-m['image_base']-s['rva']
    return None
def executable(m,va):return any(s['flags']&0x20000000 and m['image_base']+s['rva']<=va<m['image_base']+s['rva']+s['size'] for s in m['sections'])
def literal(data,m,va):
    at=offset(m,va)
    if at is None or not any(s['name']=='.rdata' and s['file_offset']<=at<s['file_offset']+s['size'] for s in m['sections']):return None
    end=data.find(b'\0',at,at+129)
    if end<at+1 or any(not 32<=b<127 for b in data[at:end]):return None
    return dict(va=va,file_offset=at,text=data[at:end].decode())
def verify_listing(context,data,m):
    begin,end=context['range'];assert begin==context['begin_file_offset'] and data[begin:begin+3]==b'\x55\x8b\xec';at=begin;names=[];third=None
    for row in context['listing']:
        raw=bytes.fromhex(row['bytes']);assert row['file_offset']==at and row['va']==address(m,at) and data[at:at+len(raw)]==raw and at+len(raw)<=end
        if raw[0] in [0xe8,0xe9] and len(raw)==5:
            target=address(m,at)+5+int.from_bytes(raw[1:],'little',signed=True);assert row['mnemonic'] in ['call','jmp'] and int(row['op_str'],16)==target
        if raw[0]==0x68 and len(raw)==5:
            value=literal(data,m,u(raw,1))
            if value:
                if value['text'] in ['ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing']:names.append(value['text']);assert row['exact_name_literal']==value
                elif len(set(names))==2 and third is None:third=value;assert row['adjacent_literal']==value
        at+=len(raw)
    assert names==context['exact_names'] and third==context['adjacent_literal'];return len(context['listing'])
def main():
    p=read(HERE/'probe.json');c=read(HERE/'contexts.json');pre=read(HERE/'preflight.json');assert pre['status']=='PASS_POINTER_FIXTURES';assert sha(HERE/'probe.json')==c['probe_sha256'] and sha(HERE/'CONTEXT_RULE.md')==c['rule_sha256'] and sha(HERE/'contexts.py')==c['code_sha256']
    for name,h in p['code'].items():assert sha(HERE/name)==h
    assert sha(ROOT/'experiments/dev_renderer_trace/report.json')==p['N121_report_sha256'];names=['ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing'];docs=0;refs=0;bytes_cached=0;images={}
    for d in p['documentation']:
        path=Path(d['path']);assert sha(path)==d['sha256'];text=path.read_text(encoding='utf-8-sig');assert len(text.splitlines())==d['lines'] and not any(name in text for name in names) and not d['hits'];docs+=1
    for image in p['images']:
        data=Path(image['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==image['sha256'];m=image['pe'];images[image['filename']]=(data,m);pe=u(data,60);assert data[pe:pe+4]==b'PE\0\0';opt=pe+24;assert u(data,opt+28)==m['image_base'];base=opt+u(data,pe+20,2)
        for j,s in enumerate(m['sections']):
            start=base+40*j;assert data[start:start+8].rstrip(b'\0').decode()==s['name'] and u(data,start+12)==s['rva'] and u(data,start+16)==s['size'] and u(data,start+20)==s['file_offset']
        for record in image['names']:
            string=record['string'];name=record['name'];at=string['file_offset'];assert data[at:at+len(name)+1]==name.encode()+b'\0' and string['va']==address(m,at);needle=string['va'].to_bytes(4,'little');expected=[]
            for s in m['sections']:
                if s['name'] not in ['.text','.rdata']:continue
                for match in re.finditer(re.escape(needle),data[s['file_offset']:s['file_offset']+s['size']]):expected.append(s['file_offset']+match.start())
            expected.sort();assert len(expected)==record['reference_count']==4 and not record['references_truncated'] and expected==[x['file_offset'] for x in record['references']];assert not record['candidate_targets'] and record['candidate_target_count']==0
            for ref in record['references']:
                x=ref['file_offset'];assert ref['va']==address(m,x) and ref['section']=='.text';assert data[x-3:x]==bytes([0x6a,len(name),0x68]);lo,hi=ref['window'];assert [lo,hi]==[x-256,x+256];cache=HERE/ref['cache_path'];assert sha(cache)==ref['cache_sha256'] and cache.read_bytes()==data[lo:hi];bytes_cached+=hi-lo
                candidates=[]
                for pointer in range(x-32,x+33):
                    if data[pointer-1]==0x68 and executable(m,u(data,pointer)):candidates.append(pointer)
                assert not candidates and not ref['candidates'];refs+=1
    assert bytes_cached<=32*1024 and refs==16 and docs==2 and len(c['contexts'])==8 and c['adjacent_literals']==8
    instructions=0;source_literals=[]
    for context in c['contexts']:
        data,m=images[context['filename']];ref=context['evidence_reference'];records=[r for image in p['images'] if image['filename']==context['filename'] for n in image['names'] for r in n['references'] if r['file_offset']==ref];assert len(records)==1;window=records[0]['window'];assert window[0]<=context['range'][0]<ref<context['range'][1]==window[1];instructions+=verify_listing(context,data,m);source_literals.append(context['adjacent_literal']['text'])
    assert sorted(source_literals)==sorted(['??STA/_streaks.xml','GameStreaks','??STA/_stats.xml','GameStats']*2)
    negative=[];original=c['contexts'][0];data,m=images[original['filename']]
    for damage in ['instruction_byte','adjacent_literal','range']:
        bad=copy.deepcopy(original)
        if damage=='instruction_byte':bad['listing'][0]['bytes']='00'+bad['listing'][0]['bytes'][2:]
        if damage=='adjacent_literal':bad['adjacent_literal']['text']='CHANGED'
        if damage=='range':bad['range'][1]=bad['range'][0]
        try:verify_listing(bad,data,m)
        except (AssertionError,KeyError):negative.append(damage)
        else:raise AssertionError('Accepted damaged '+damage)
    result=dict(status='PASS_BOUNDED_NAME_CONTEXTS',probe_sha256=sha(HERE/'probe.json'),contexts_sha256=sha(HERE/'contexts.json'),code_sha256=sha(HERE/'check.py'),documentation_files=docs,exact_documentation_hits=0,literal_pointer_references=refs,cached_reference_bytes=bytes_cached,callback_associations=0,prologue_contexts=8,instruction_records_rawverified=instructions,context_literals=source_literals,negative_checks=negative,scope='Two phrases are pushed as length-specified strings in boundedstats/streaks XMLcontexts. No documentedAPI/callbackrole, encryption-key/IV semantics, cipherbuilder/runtime/globalabsence/authorship proof or plaintext recovery.')
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
