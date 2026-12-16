"""Independent masked-anchor/string/PE/relative-field audit; no Capstone import."""
import copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def u(data,start,size):return int.from_bytes(data[start:start+size],'little')
def metadata(data):
    assert data[:2]==b'MZ';at=u(data,60,4);assert data[at:at+4]==b'PE\0\0';count=u(data,at+6,2);optional=u(data,at+20,2);opt=at+24;assert u(data,opt,2)==267;base=u(data,opt+28,4);size=u(data,opt+56,4);table=opt+optional;sections=[]
    for i in range(count):
        start=table+40*i;sections.append(dict(name=data[start:start+8].rstrip(b'\0').decode(),virtual_size=u(data,start+8,4),rva=u(data,start+12,4),size=u(data,start+16,4),file_offset=u(data,start+20,4),flags=u(data,start+36,4)))
    return dict(image_base=base,image_size=size,coff_timestamp=u(data,at+8,4),sections=sections)
def vaddr(m,offset):
    s=next(s for s in m['sections'] if s['file_offset']<=offset<s['file_offset']+s['size']);return m['image_base']+s['rva']+offset-s['file_offset']
def verify_fp(fp,source,sourceva,m):
    raw=bytes.fromhex(fp['bytes']);mask=bytes.fromhex(fp['mask']);assert source[:len(raw)]==raw and fp['length']==len(raw)==len(mask);expected=bytearray(b'\xff'*len(raw));at=0;fields=0
    for instruction in fp['instructions']:
        b=bytes.fromhex(instruction['bytes']);assert instruction['va']==sourceva+at and raw[at:at+len(b)]==b
        for field in instruction['fields']:
            offset=field['offset'];size=field['size'];assert 0<=offset<offset+size<=len(b)
            if field['kind']=='relative_branch':
                assert (b[0] in [0xe8,0xe9] and offset==1 and size==4) or (b[:1]==b'\x0f' and b[1] in range(0x80,0x90) and offset==2 and size==4) or (b[0] in range(0x70,0x80) and offset==1 and size==1)
                target=instruction['va']+len(b)+int.from_bytes(b[offset:offset+size],'little',signed=True);assert target==field['value']
            else:assert u(b,offset,size)==field['value'] and m['image_base']<=field['value']<m['image_base']+m['image_size']
            expected[at+offset:at+offset+size]=b'\0'*size;fields+=1
        at+=len(b)
    assert at==len(raw) and bytes(expected)==mask and fp['concrete_bytes']==sum(bool(v) for v in mask)>=32
    return fields
def masked_hits(data,m,fp):
    raw=bytes.fromhex(fp['bytes']);mask=bytes.fromhex(fp['mask']);runs=[];start=None
    for i,b in enumerate(mask+b'\0'):
        if b and start is None:start=i
        if not b and start is not None:runs.append((i-start,start));start=None
    length,anchor=max(runs);needle=raw[anchor:anchor+length];hits=[]
    for s in m['sections']:
        if s['name']!='.text' or not(s['flags']&0x20000000):continue
        begin=s['file_offset'];end=begin+s['size'];at=begin
        while True:
            found=data.find(needle,at,end)
            if found<0:break
            offset=found-anchor
            if begin<=offset and offset+len(raw)<=end and all(not bit or data[offset+i]==raw[i] for i,bit in enumerate(mask)):hits.append(dict(file_offset=offset,va=vaddr(m,offset)))
            at=found+1
    return hits
def strings(data,m):
    candidates=[];matched=longs=0
    for s in m['sections']:
        if s['name']!='.rdata':continue
        at=s['file_offset'];end=at+s['size']
        while at<end:
            if not 32<=data[at]<127:at+=1;continue
            first=at
            while at<end and 32<=data[at]<127:at+=1
            value=data[first:at]
            if len(value)<4:continue
            keys=[w for w in ['eye','secret','cipher','encrypt'] if w in value.decode('ascii').lower()]
            if not keys:continue
            matched+=1
            if len(value)>256:longs+=1;continue
            priority=0 if 'cipher' in keys or 'encrypt' in keys else 1 if 'secret' in keys else 2;candidates.append(dict(priority=priority,file_offset=first,va=vaddr(m,first),text=value.decode(),keywords=keys))
    candidates.sort(key=lambda d:(d['priority'],d['file_offset']));return dict(matched_strings=matched,long_skipped=longs,eligible_strings=len(candidates),selected=candidates[:80],truncated=len(candidates)>80)
def main():
    r=read(HERE/'report.json');pre=read(HERE/'preflight.json');assert pre['status']=='PASS_STATIC_FINGERPRINT_ONLY' and sha(HERE/'preflight.json')==r['preflight_sha256']
    for f,h in r['code'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/installed_binary/scan.json')==r['N115_scan_sha256'] and sha(ROOT/'experiments/installed_binary/disassembly.json')==r['N115_listing_sha256']
    blobs=[]
    for record in r['records']:
        data=Path(record['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==record['sha256'] and len(data)==record['bytes'];m=metadata(data);assert m==record['pe'];hits=masked_hits(data,m,r['fingerprint']);assert hits[:64]==record['fingerprint_matches'] and (len(hits)>64)==record['matches_truncated'];assert strings(data,m)==record['keyword_strings'];blobs.append(data)
    source=r['source_cache'];assert sha(HERE/source['path'])==source['sha256'];cached=(HERE/source['path']).read_bytes();assert len(cached)==source['bytes']==256 and cached==blobs[0][r['source_file_offset']:r['source_file_offset']+256];assert vaddr(r['records'][0]['pe'],r['source_file_offset'])==r['source_va'];fields=verify_fp(r['fingerprint'],cached,r['source_va'],r['records'][0]['pe'])
    assert r['records'][0]['fingerprint_matches']==[dict(file_offset=r['source_file_offset'],va=r['source_va'])] and not r['records'][1]['fingerprint_matches'];assert not r['trace_performed'] and r['status']=='UNKNOWN_NO_UNIQUE_PEER' and r['total_cached_code_bytes']==256 and r['total_referenced_strings']==0
    for record in r['records']:assert 'references' not in record and 'peer_cache' not in record
    call=0x21f22e;assert blobs[0][call]==0xe8;target=vaddr(r['records'][0]['pe'],call)+5+int.from_bytes(blobs[0][call+1:call+5],'little',signed=True);assert target==r['source_va']
    negatives=[]
    for damage in ['unmasked_opcode','masked_operand_value','source_byte']:
        fp=copy.deepcopy(r['fingerprint']);data=cached
        if damage=='unmasked_opcode':fp['bytes']=('00' if fp['bytes'][:2]!='00' else '01')+fp['bytes'][2:]
        if damage=='masked_operand_value':
            instruction=next(i for i in fp['instructions'] if i['fields']);instruction['fields'][0]['value']+=1
        if damage=='source_byte':data=bytes([data[0]^1])+data[1:]
        try:verify_fp(fp,data,r['source_va'],r['records'][0]['pe'])
        except AssertionError:negatives.append(damage)
        else:raise AssertionError('Accepted corrupt '+damage)
    result=dict(status='PASS_BOUNDED_STATIC_UNKNOWN',report_sha256=sha(HERE/'report.json'),code_sha256=sha(HERE/'check_resolved.py'),fingerprint_length=r['fingerprint']['length'],concrete_bytes=r['fingerprint']['concrete_bytes'],masked_fields=fields,source_matches=1,development_matches=0,keyword_string_counts=[len(x['keyword_strings']['selected']) for x in r['records']],known_source_relative_call_verified=True,negative_checks=negatives,scope='Raw mask/anchor scanning and selectedstring/PE/hash verification only. No devpeer absence/function identity/cipher/plaintext/authorship proof. Two observed phrases remain uninterpreted source leads.')
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
