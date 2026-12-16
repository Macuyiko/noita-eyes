import hashlib
import importlib.util
import json
import struct
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parent.parent
sha = lambda b: hashlib.sha256(b).hexdigest()
spec = importlib.util.spec_from_file_location('small_cfg', P.parent/'save_buffer_transform/run.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
TARGET = 0x61ed60


def branches(b, start, size, va):
    out = []
    for off in range(start, start+size-4):
        if b[off] in (0xe8,0xe9):
            dest = (va+off-start+5+struct.unpack_from('<i',b,off+1)[0]) & 0xffffffff
            if dest == TARGET:
                out.append(dict(file_offset=off,va=va+off-start,bytes=b[off:off+5].hex()))
    return out


def main():
    # Verify file-offset / VA arithmetic on a deliberately unaligned fixture.
    tiny = bytearray(b'\x90'*64)
    tiny[13:18] = b'\xe8'+struct.pack('<i',TARGET-(0x1000+13+5))
    assert branches(tiny,0,len(tiny),0x1000) == [dict(file_offset=13,va=0x100d,bytes=bytes(tiny[13:18]).hex())]
    tiny[14] ^= 1
    assert branches(tiny,0,len(tiny),0x1000) == []
    fixtures = h.preflight()
    source = Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe')
    b = source.read_bytes()
    assert sha(b) == '808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'
    m = h.h.pe(b)
    candidates = []
    for s in m['sections']:
        if s['flags'] & 0x20000000:
            va = h.h.va(m,s['offset'])
            candidates.extend(branches(b,s['offset'],s['size'],va))
    candidates.sort(key=lambda x:x['file_offset'])
    contexts = []
    (P/'cache').mkdir(exist_ok=True)
    for item in candidates[:16]:
        off = item['file_offset']
        s = h.h.sec(m,off)
        start = b.rfind(b'\x55\x8b\xec',max(s['offset'],off-2048),off+1)
        if start < 0:
            contexts.append(dict(candidate=item,status='NO_PROLOGUE'))
            continue
        end = min(s['offset']+s['size'],off+2048)
        raw = b[start:end]
        va = h.h.va(m,start)
        cache = P/'cache'/f'{off}.bin'
        assert not cache.exists()
        cache.write_bytes(raw)
        graph = h.cfg(raw,va)
        at = next((i for i in graph['instructions'] if i['va']==item['va']),None)
        contexts.append(dict(candidate=item,start_file=start,end_file=end,start_va=va,
                             cache='cache/'+cache.name,cache_sha256=sha(raw),graph=graph,
                             candidate_instruction=at))
    pointers = []
    at = 0
    needle = struct.pack('<I',TARGET)
    while True:
        at = b.find(needle,at)
        if at < 0:break
        pointers.append(at)
        at += 1
    pointer_contexts = []
    for off in pointers[:16]:
        start,end = max(0,off-128),min(len(b),off+132)
        raw = b[start:end]
        path = P/'cache'/f'pointer_{off}.bin'
        assert not path.exists()
        path.write_bytes(raw)
        pointer_contexts.append(dict(file_offset=off,start_file=start,end_file=end,
                                     cache='cache/'+path.name,cache_sha256=sha(raw)))
    result = dict(source=str(source),source_sha256=sha(b),target_va=TARGET,
                  pe=m,branch_candidates=candidates,contexts=contexts,
                  pointer_candidates=pointers,pointer_contexts=pointer_contexts,
                  fixtures=fixtures,plan_sha256=sha((P/'PLAN.md').read_bytes()),
                  code_sha256=sha(Path(__file__).read_bytes()),
                  cfg_sha256=sha((P.parent/'save_buffer_transform/run.py').read_bytes()),
                  pe_helper_sha256=sha((P.parent/'eye_named_refs/run.py').read_bytes()),
                  corpus_sha256=sha((ROOT/'data/corpus.json').read_bytes()))
    (P/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    listing=[]
    for c in contexts:
        listing.append('CONTEXT '+str(c['candidate']))
        if 'graph' in c:
            listing.extend(hex(i['va'])+' '+i['bytes']+' '+i.get('mnemonic','?')+' '+i.get('operands','') for i in c['graph']['instructions'])
    (P/'listing.txt').write_text('\n'.join(listing)+'\n')
    print(json.dumps(dict(branches=candidates,pointers=pointers,
                         contexts=[dict(site=hex(c['candidate']['va']),instructions=len(c.get('graph',{}).get('instructions',[])),
                                        reached=bool(c.get('candidate_instruction')),outside=c.get('graph',{}).get('outside_edges')) for c in contexts]),indent=2))


if __name__=='__main__':main()
