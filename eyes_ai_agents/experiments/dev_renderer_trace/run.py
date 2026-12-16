import hashlib,importlib.metadata,json,re
from pathlib import Path
import capstone
from static import file_to_va,fingerprint,matches,pe,relative_refs,va_to_file
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];CACHE=HERE/'cache'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def cache(name,blob):
    path=CACHE/name;assert not path.exists();path.write_bytes(blob);return dict(path=str(path.relative_to(HERE)),bytes=len(blob),sha256=sha(path))
def ascii_at(data,metadata,va):
    offset=va_to_file(metadata,va)
    if offset is None:return None
    section=next((s for s in metadata['sections'] if s['name']=='.rdata' and s['file_offset']<=offset<s['file_offset']+s['size']),None)
    if section is None:return None
    end=data.find(b'\0',offset,min(offset+513,section['file_offset']+section['size']))
    if end<offset+4 or end-offset>512:return None
    raw=data[offset:end]
    if not all(32<=c<127 for c in raw):return None
    return dict(file_offset=offset,va=va,text=raw.decode('ascii'))
def keyword_strings(data,metadata):
    selected=[];long_count=0;matches_count=0
    for s in metadata['sections']:
        if s['name']!='.rdata':continue
        blob=data[s['file_offset']:s['file_offset']+s['size']]
        for m in re.finditer(rb'[\x20-\x7e]{4,}',blob):
            lower=m.group().lower();words=[w for w in [b'eye',b'secret',b'cipher',b'encrypt'] if w in lower]
            if not words:continue
            matches_count+=1
            if len(m.group())>256:long_count+=1;continue
            priority=0 if b'cipher' in words or b'encrypt' in words else (1 if b'secret' in words else 2);offset=s['file_offset']+m.start();selected.append(dict(priority=priority,file_offset=offset,va=file_to_va(metadata,offset),text=m.group().decode('ascii'),keywords=[w.decode() for w in words]))
    selected.sort(key=lambda r:(r['priority'],r['file_offset']));return dict(matched_strings=matches_count,long_skipped=long_count,eligible_strings=len(selected),selected=selected[:80],truncated=len(selected)>80)
def main():
    pre=read(HERE/'preflight.json');assert pre['status']=='PASS_STATIC_FINGERPRINT_ONLY'
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    oldfile=ROOT/'experiments/installed_binary/scan.json';old=read(oldfile);knownfile=ROOT/'experiments/installed_binary/disassembly.json';known=read(knownfile);knowncall=next(i for i in known['instructions'] if i['file_offset']==0x21f22e);assert knowncall['mnemonic']=='call' and knowncall['operands'][0]['imm']==0x61ec60
    records=[];payload=[]
    for previous in old['reports']:
        path=Path(previous['path']);data=path.read_bytes();actual=hashlib.sha256(data).hexdigest();assert actual==previous['sha256'],'N115input changed; no oldaddress interpretation allowed'
        metadata=pe(data);payload.append(data);records.append(dict(filename=previous['filename'],path=str(path),bytes=len(data),sha256=actual,pe=metadata,keyword_strings=keyword_strings(data,metadata)))
    CACHE.mkdir(exist_ok=True);sourceva=0x61ec60;sourceoffset=va_to_file(records[0]['pe'],sourceva);source=payload[0][sourceoffset:sourceoffset+256];sourcecache=cache('source256.bin',source);fp=fingerprint(source,sourceva,records[0]['pe']['image_base'],records[0]['pe']['image_size']);qualified=fp['concrete_bytes']>=32;trace=False
    for record,data in zip(records,payload):
        hits,truncated=matches(data,record['pe'],fp) if qualified else ([],False);record.update(fingerprint_matches=hits,matches_truncated=truncated)
    if qualified and len(records[0]['fingerprint_matches'])==1 and records[0]['fingerprint_matches'][0]['va']==sourceva and len(records[1]['fingerprint_matches'])==1 and not any(r['matches_truncated'] for r in records):trace=True
    totalcode=sourcecache['bytes'];absolute_strings=0;decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);decoder.detail=True
    if trace:
        for image,(record,data) in enumerate(zip(records,payload)):
            hit=record['fingerprint_matches'][0];offset=hit['file_offset'];record['peer_cache']=cache(f'peer{image}.bin',data[offset:offset+512]);totalcode+=record['peer_cache']['bytes'];refs=relative_refs(data,record['pe'],hit['va']);record['relative_reference_count']=len(refs);record['references_truncated']=len(refs)>16;record['references']=[]
            text=next(s for s in record['pe']['sections'] if s['name']=='.text')
            for index,ref in enumerate(refs[:16]):
                lo=max(text['file_offset'],ref['file_offset']-1024);hi=min(text['file_offset']+text['size'],ref['file_offset']+1024);blob=data[lo:hi];entry=dict(ref,window=[lo,hi],cache=cache(f'caller{image}_{index}.bin',blob),alignment='RAW_RELATIVE_MATCH_ONLY',listing=[],referenced_strings=[]);totalcode+=len(blob)
                prologues=[lo+m.start() for m in re.finditer(b'\x55\x8b\xec',data[lo:ref['file_offset']])]
                if prologues:
                    begin=prologues[-1]
                    for i in decoder.disasm(data[begin:hi],file_to_va(record['pe'],begin)):
                        at=va_to_file(record['pe'],i.address);entry['listing'].append(dict(file_offset=at,va=i.address,bytes=i.bytes.hex(),mnemonic=i.mnemonic,op_str=i.op_str))
                        if at==ref['file_offset'] and i.mnemonic in ['call','jmp'] and i.operands[0].type==capstone.CS_OP_IMM and i.operands[0].imm==hit['va']:entry['alignment']='LINEAR_PROLOGUE_CANDIDATE'
                        if absolute_strings<64:
                            for op in i.operands:
                                value=op.imm if op.type==capstone.CS_OP_IMM else op.mem.disp if op.type==capstone.CS_OP_MEM and not op.mem.base and not op.mem.index else None
                                if value is not None:
                                    string=ascii_at(data,record['pe'],value)
                                    if string and absolute_strings<64:entry['referenced_strings'].append(string);absolute_strings+=1
                        if i.mnemonic.startswith('ret'):break
                if image==0 and ref['file_offset']==knowncall['file_offset']:
                    assert data[ref['file_offset']:ref['file_offset']+5].hex()==knowncall['bytes'];entry['alignment']='N115_VERIFIED_INSTRUCTION'
                record['references'].append(entry)
    assert totalcode<=70*1024 and absolute_strings<=64
    report=dict(status='PEER_CANDIDATE_LOCATED' if trace else 'UNKNOWN_NO_UNIQUE_PEER',source_va=sourceva,source_file_offset=sourceoffset,source_cache=sourcecache,fingerprint=fp,qualified=qualified,trace_performed=trace,records=records,total_cached_code_bytes=totalcode,total_referenced_strings=absolute_strings,N115_scan_sha256=sha(oldfile),N115_listing_sha256=sha(knownfile),preflight_sha256=sha(HERE/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','static.py','preflight.py','run.py']},tool=dict(package=importlib.metadata.version('capstone'),binding=capstone.__version__,core=capstone.cs_version()),scope='Fixed masked-byte peer candidates/direct-relative byte references/selectedASCIIstrings only; no runtime reachability, compiled-out claim, cipherconstruction/key/plaintext or pristine-build authentication.')
    save(HERE/'report.json',report);print(json.dumps({key:value for key,value in report.items() if key not in ['fingerprint','records','code']},indent=2))
    for record in records:print(record['filename'],'peerhits',record['fingerprint_matches'],'keywords',record['keyword_strings']['eligible_strings'],'refs',record.get('relative_reference_count'),flush=True)
if __name__=='__main__':main()
