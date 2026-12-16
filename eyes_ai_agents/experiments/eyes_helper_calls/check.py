"""Independent byte/edge/acquisition check and static bitmap arithmetic."""
import copy,hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_cfg',P.parent/'save_buffer_transform/check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def verify(r,b,parent):
    assert r['source_sha256']==hashlib.sha256(b).hexdigest()=='808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'
    m=h.h.metadata(b);assert m==r['pe'];caller=next(f for f in parent['images'][0]['functions'] if f['va']==0x61ec60)
    calls=[i for i in caller['graph']['instructions'] if i['kind']=='DIRECT_CALL']
    targets=[]
    for i in calls:
        off=h.h.physical(m,i['va']);raw=b[off:off+5];assert raw[0]==0xe8 and raw.hex()==i['bytes']
        target=i['va']+5+int.from_bytes(raw[1:],'little',signed=True);assert target==i['call_target'];targets.append(target)
    assert targets==[0x61e880,0x61eaf0,0x61e5c0,0x8d8a70]==[f['va'] for f in r['functions']]
    total=n=k=0;calls=[];strings=[]
    for f in r['functions']:
        off=h.h.physical(m,f['va']);assert off==f['file_offset'];s=h.h.section(m,off);assert s['flags']&0x20000000
        end=min(off+4096,s['offset']+s['size']);raw=(P/f['cache']['path']).read_bytes();assert raw==b[off:end] and len(raw)==f['cache']['bytes'] and sha(P/f['cache']['path'])==f['cache']['sha256'];total+=len(raw)
        a,c=h.graph(f['graph'],raw,f['va']);n+=a;k+=c
        for i in f['graph']['instructions']:
            assert i['file_offset']==h.h.physical(m,i['va'])
            if i['kind'] in ('DIRECT_CALL','INDIRECT_CALL'):calls.append({'parent_va':f['va'],'site_va':i['va'],'kind':i['kind'],'target_va':i['call_target']})
            for a in i['fields']:
                loc=h.h.physical(m,a['value']);ss=h.h.section(m,loc) if loc is not None else None
                if not ss or ss['name']!='.rdata':continue
                stops=[p for p in range(loc,min(loc+129,ss['offset']+ss['size'])) if b[p]==0]
                if not stops:continue
                text=b[loc:stops[0]]
                if 4<=len(text)<=128 and all(32<=x<127 for x in text) and len(strings)<32 and not any(x['file_offset']==loc for x in strings):strings.append({'file_offset':loc,'va':a['value'],'text':text.decode()})
    assert total==16384 and calls==r['uninspected_calls'] and strings==r['strings']
    return total,n,k

def bitmaps(r):
    instructions=r['functions'][0]['graph']['instructions'];stores={}
    for i in instructions:
        if not 0x61e8ca<=i['va']<0x61e90f:continue
        raw=bytes.fromhex(i['bytes'])
        if raw[:2]==b'\xc7\x06':offset=0;value=int.from_bytes(raw[2:],'little')
        else:assert raw[:2]==b'\xc7\x46' and len(raw)==7;offset=raw[2];value=int.from_bytes(raw[3:],'little')
        assert offset not in stores;stores[offset]=value
    assert sorted(stores)==list(range(0,40,4))
    byva={i['va']:bytes.fromhex(i['bytes']) for i in instructions}
    bindings={0x61e920:'8134c6b51dc5b6',0x61e927:'8174c6040e25c300',0x61e934:'81060b826220',0x61e93d:'815604f6633100',0x61e9a2:'c7070b000000',0x61e9a8:'c7470407000000',0x61e9fd:'c740100d0b0aff',0x61ea07:'c740140d0b0aff',0x61ea11:'c740180d0b0aff',0x61ea1a:'8d0c40',0x61ea20:'c744c8100d0b0aff',0x61ea2a:'8d0c40',0x61ea30:'c744c8140d0b0aff',0x61ea3a:'40',0x61ea3b:'8d0c40',0x61ea41:'c704c80d0b0aff',0x61ea48:'b901000000',0x61ea50:'48',0x61ea72:'0facf301',0x61ea78:'d1ee',0x61ea7a:'2401',0x61ea90:'034df0',0x61ea93:'891488'}
    for va,code in bindings.items():assert byva[va].hex()==code
    xlo=int.from_bytes(byva[0x61e920][3:],'little');xhi=int.from_bytes(byva[0x61e927][4:],'little');alo=int.from_bytes(byva[0x61e934][2:],'little');ahi=int.from_bytes(byva[0x61e93d][3:],'little')
    for lowoff,highoff in [(8,12),(16,20),(24,28),(32,36)]:
        # Every remaining pair receives identical low ADD and high ADC.
        assert any(bytes.fromhex(i['bytes'])==b'\x81\x46'+bytes([lowoff])+alo.to_bytes(4,'little') for i in instructions)
        assert any(bytes.fromhex(i['bytes'])==b'\x81\x56'+bytes([highoff])+ahi.to_bytes(4,'little') for i in instructions)
    outline={(x,y) for y,xs in [(0,[4,5,6]),(1,[2,3,7,8]),(2,[1,9]),(3,[0,10]),(4,[1,9]),(5,[2,3,7,8]),(6,[4,5,6])] for x in xs}
    out=[]
    for digit,center in enumerate([(5,3),(5,2),(6,3),(5,4),(4,3)]):
        lo=stores[8*digit]^xlo;hi=stores[8*digit+4]^xhi
        summed=lo+alo;lo=summed&0xffffffff;hi=(hi+ahi+(summed>>32))&0xffffffff
        whole=(((stores[8*digit+4]<<32)|stores[8*digit])^((xhi<<32)|xlo))+((ahi<<32)|alo)
        whole&=(1<<64)-1;assert whole==(hi<<32)|lo
        direct={(x,y) for y in range(1,6) for x in range(11) if (whole>>((y-1)*11+x+1))&1}
        physical=set()
        for y in range(1,6):
            for x in range(11):
                lo=(lo>>1)|((hi&1)<<31);hi>>=1
                if lo&1:physical.add((x,y))
        assert physical==direct
        cx,cy=center;cross={(cx,cy),(cx-1,cy),(cx+1,cy),(cx,cy-1),(cx,cy+1)}
        # Six fixed border pixels at rows0,6 are set outside the packed loop.
        fixed={(x,y) for y in [0,6] for x in [4,5,6]}
        pixels=direct|fixed;assert pixels==outline|cross
        out.append({'digit':digit,'word_hex':hex(whole),'pupil_center_xy':list(center),'ascii':[''.join('#' if (x,y) in pixels else ' ' for x in range(11)) for y in range(7)]})
    return {'interpretation':'Post-acquisition static arithmetic reconstruction of literal 11x7 glyphs; independent 32-bit carry/shift and 64-bit formulations agree. Normal instruction semantics manually read, no machine execution. Five pupil centers match center/up/right/down/left; not cipher keys.','glyphs':out}

def main():
    r=json.loads((P/'report.json').read_text());parent=json.loads((P.parent/'eye_asset_peer/report.json').read_text())
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','producer_sha256':P/'run.py','cfg_helper_sha256':P.parent/'save_buffer_transform/run.py','pe_helper_sha256':P.parent/'eye_named_refs/run.py','parent_report_sha256':P.parent/'eye_asset_peer/report.json','corpus_sha256':ROOT/'data/corpus.json'}.items():assert r[key]==sha(path)
    assert len(r['preflight'])==6
    for pf in r['preflight']:h.graph(pf['graph'],bytes.fromhex(pf['code']),0x1000)
    b=Path(r['source_path']).read_bytes();total,n,k=verify(r,b,parent);damages=0
    for mode in range(3):
        bad=copy.deepcopy(r)
        if mode==0:bad['functions'][0]['cache']['sha256']='0'*64
        elif mode==1:bad['functions'][0]['file_offset']+=1
        else:next(i for i in bad['functions'][0]['graph']['instructions'] if i['edges'])['edges'][0]+=1
        try:verify(bad,b,parent)
        except AssertionError:damages+=1
    assert damages==3
    glyphs=bitmaps(r);(P/'glyphs.json').write_text(json.dumps(glyphs,indent=2)+'\n')
    out={'status':'PASS_FOUR_CALLEE_BYTE_EDGE_AUDIT','cached_bytes':total,'instruction_records':n,'operand_fields':k,'uninspected_call_sites':len(r['uninspected_calls']),'preflight_cases':6,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'glyphs_sha256':sha(P/'glyphs.json'),'checker_sha256':sha(Path(__file__)),'independent_cfg_helper_sha256':sha(P.parent/'save_buffer_transform/check.py'),'independent_pe_helper_sha256':sha(P.parent/'eye_named_refs/check.py'),'scope':'Static byte/edge and bounded acquisition audit; post-acquisition literal bitmap interpretation, not independent normal-instruction decoder, formal semantics, runtime or recovered cipher.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
