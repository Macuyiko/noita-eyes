"""Independent PE arithmetic, literal PUSH fields and bounded cache audit; no disassembler."""
import copy,hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
def u(b,i,n=4):return int.from_bytes(b[i:i+n],'little')
def metadata(b):
    e=u(b,60);assert b[:2]==b'MZ' and b[e:e+4]==b'PE\0\0' and u(b,e+4,2)==332;opt=e+24;assert u(b,opt,2)==267;base=u(b,opt+28);sections=[]
    for i in range(u(b,e+6,2)):
        at=opt+u(b,e+20,2)+40*i;sections.append(dict(name=b[at:at+8].split(b'\0')[0].decode(),rva=u(b,at+12),size=u(b,at+16),offset=u(b,at+20),flags=u(b,at+36)))
    return {'base':base,'sections':sections}
def section(m,p):return next((s for s in m['sections'] if s['offset']<=p<s['offset']+s['size']),None)
def address(m,p):
    s=section(m,p);assert s is not None;return m['base']+s['rva']+p-s['offset']
def physical(m,v):
    for s in m['sections']:
        d=v-m['base']-s['rva']
        if 0<=d<s['size']:return s['offset']+d
def matches(b,pat):return [x.start() for x in re.finditer(b'(?='+re.escape(pat)+b')',b)]
def verify_image(image,b):
    assert image['sha256']==sha(b) and image['bytes']==len(b);m=metadata(b);assert image['pe']==m;refs=checked=0
    assert [x['name'] for x in image['names']]==['ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing']
    possible=[];strings=[]
    for name in image['names']:
        starts=matches(b,name['name'].encode()+b'\0');assert starts==[x['string_file_offset'] for x in name['occurrences']]
        for occ in name['occurrences']:
            v=address(m,occ['string_file_offset']);assert occ['string_va']==v;hits=matches(b,v.to_bytes(4,'little'));assert len(hits)==occ['pointer_count'] and occ['truncated']==(len(hits)>16) and hits[:16]==[x['pointer_file_offset'] for x in occ['references']]
            for r in occ['references']:
                p=r['pointer_file_offset'];refs+=1;assert r['pointer_va']==address(m,p);s=section(m,p);lo=max(s['offset'],p-256);hi=min(s['offset']+s['size'],p+256);cache=(P/r['cache']['path']).read_bytes();assert r['window_start']==lo and cache==b[lo:hi] and len(cache)==r['cache']['bytes'] and sha(cache)==r['cache']['sha256'];pro=[x for x in matches(cache[:p-lo],b'\x55\x8b\xec')];pro=lo+pro[-1] if pro else None;assert pro==r['prologue_file_offset']
                at=pro;exact=0
                for ins in r['instructions']:
                    raw=bytes.fromhex(ins['bytes']);assert ins['file_offset']==at and ins['va']==address(m,at) and raw==b[at:at+len(raw)] and at+len(raw)<=hi;at+=len(raw);checked+=1
                    for f in ins['fields']:
                        assert 0<=f['offset'] and f['offset']+f['size']<=len(raw)
                        encoded=u(raw,f['offset'],f['size']);mask=(1<<(8*f['size']))-1
                        relative=(raw[0] in (0xe8,0xe9,0xeb,0xe0,0xe1,0xe2,0xe3) or 0x70<=raw[0]<=0x7f or (raw[:1]==b'\x0f' and len(raw)>1 and 0x80<=raw[1]<=0x8f))
                        if relative and f['kind']=='immediate':assert (ins['va']+len(raw)+int.from_bytes(raw[f['offset']:f['offset']+f['size']],'little',signed=True))&0xffffffff==f['value']&0xffffffff
                        else:assert encoded==f['value']&mask
                        if ins['file_offset']+f['offset']==p:
                            # Every actual selected name reference is an unambiguous 68 imm32.
                            assert raw==b'\x68'+v.to_bytes(4,'little') and f=={'kind':'immediate','value':v,'offset':1,'size':4} and ins['mnemonic']=='push';exact+=1
                        loc=physical(m,f['value']);ss=section(m,loc) if loc is not None else None
                        if not ss or ss['name']!='.rdata':continue
                        end=b.find(b'\0',loc,min(loc+129,ss['offset']+ss['size']))
                        if end<loc+4:continue
                        rawtext=b[loc:end]
                        if all(32<=c<127 for c in rawtext) and len(strings)<32 and all(x['file_offset']!=loc for x in strings):strings.append({'file_offset':loc,'va':f['value'],'text':rawtext.decode()})
                assert exact==1 and r['classification']=='DECODED_ADDRESS_FIELD_CANDIDATE'
                pairs=[]
                for a in [p-1,p-6]:
                    if a<0 or a+10>len(b) or b[a]!=104 or b[a+5]!=104:continue
                    left,right=u(b,a+1),u(b,a+6)
                    other=right if a+1==p and left==v else left if a+6==p and right==v else None
                    loc=physical(m,other) if other is not None else None;ss=section(m,loc) if loc is not None else None
                    if ss and ss['flags']&0x20000000:pairs.append({'pair_file_offset':a,'function_va':other,'function_file_offset':loc})
                assert pairs==r['adjacent_push_pairs'];possible+=pairs
    assert not possible and not image['function_candidates'] and image['distinct_function_pair_candidates_total']==0 and strings==image['nearby_strings']
    return refs,checked
def main():
    report=json.loads((P/'report.json').read_text());assert report['producer_sha256']==sha((P/'run.py').read_bytes()) and report['protocol_sha256']==sha((P/'PROTOCOL.md').read_bytes()) and report['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes());assert report['preflight']['positive_orientations']==2 and report['preflight']['negative_cases']==3
    totals=[0,0];data=[]
    for image in report['images']:
        b=Path(image['path']).read_bytes();data.append(b);counts=verify_image(image,b);totals=[a+c for a,c in zip(totals,counts)]
    assert totals[0]==16;damages=0
    for mode in range(3):
        bad=copy.deepcopy(report['images'][0]);b=data[0]
        if mode==0:bad['names'][0]['occurrences'][0]['string_va']+=1
        elif mode==1:bad['names'][0]['occurrences'][0]['references'][0]['window_start']+=1
        else:b=bytearray(b);b[bad['names'][0]['occurrences'][0]['string_file_offset']]=ord('X');b=bytes(b);bad['sha256']=sha(b)
        try:verify_image(bad,b)
        except AssertionError:damages+=1
    assert damages==3
    out={'status':'PASS_NAMED_POINTER_BYTES_AND_BOUNDS','reference_count':totals[0],'cached_instruction_bytes_checked_records':totals[1],'function_pair_candidates':0,'damage_cases':damages,'report_sha256':sha((P/'report.json').read_bytes()),'producer_sha256':sha((P/'run.py').read_bytes()),'checker_sha256':sha(Path(__file__).read_bytes()),'scope':'PE/source/cache/address/PUSH evidence; not full instruction decoder equivalence, runtime semantics or cipher identity.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
