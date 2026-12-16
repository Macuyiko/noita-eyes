import hashlib
import json
import struct
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXE_PATH = Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe')
EXE_SHA = '808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'
N758_RESULT = ROOT / 'experiments/placement_boundary_followup/result.json'


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def parse_pe(data: bytes):
    assert data[:2] == b'MZ'
    pe_off = struct.unpack_from('<I', data, 0x3C)[0]
    assert data[pe_off:pe_off + 4] == b'PE\x00\x00'
    num_sec = struct.unpack_from('<H', data, pe_off + 6)[0]
    opt_size = struct.unpack_from('<H', data, pe_off + 20)[0]
    image_base = struct.unpack_from('<I', data, pe_off + 24 + 28)[0]
    sec_table = pe_off + 24 + opt_size
    sections = []
    for i in range(num_sec):
        entry = sec_table + 40 * i
        name = data[entry:entry + 8].rstrip(b'\x00').decode('latin1')
        vsize, rva, raw_size, raw_off = struct.unpack_from('<4I', data, entry + 8)
        flags = struct.unpack_from('<I', data, entry + 36)[0]
        sections.append({
            'name': name, 'rva': rva, 'vsize': vsize,
            'offset': raw_off, 'size': raw_size, 'flags': flags,
        })
    return {'image_base': image_base, 'sections': sections}


def find_sec_by_off(pe, off: int):
    for s in pe['sections']:
        if s['offset'] <= off < s['offset'] + s['size']:
            return s
    return None


def find_sec_by_va(pe, va: int):
    base = pe['image_base']
    for s in pe['sections']:
        if base + s['rva'] <= va < base + s['rva'] + s['size']:
            return s
    return None


def off_to_va(pe, off: int) -> int:
    s = find_sec_by_off(pe, off)
    assert s is not None, f'unmapped offset {off}'
    return pe['image_base'] + s['rva'] + (off - s['offset'])


def va_to_off(pe, va: int):
    s = find_sec_by_va(pe, va)
    if s is None:
        return None
    return s['offset'] + (va - (pe['image_base'] + s['rva']))


def all_hits(data: bytes, pat: bytes):
    out = []
    at = 0
    while (at := data.find(pat, at)) >= 0:
        out.append(at)
        at += 1
    return out


def read_ascii_at_va(data: bytes, pe, va: int, min_len=4, max_len=96):
    s = find_sec_by_va(pe, va)
    if s is None or (s['flags'] & 0x20000000):
        return None
    off = va_to_off(pe, va)
    if off is None or off >= len(data):
        return None
    chunk = data[off:off + max_len]
    nul = chunk.find(b'\x00')
    if nul < min_len:
        return None
    raw = chunk[:nul]
    if all(32 <= b < 127 for b in raw):
        return raw.decode('ascii')
    return None


def scan_window(data: bytes, pe, center_off: int, half=256, watched_vas=(0x61ed60, 0x61fe80, 0x44d070, 0xb0a590)):
    sec = find_sec_by_off(pe, center_off)
    w0 = max(sec['offset'], center_off - half)
    w1 = min(sec['offset'] + sec['size'], center_off + half)
    strings = []
    seen_str = set()
    calls = []
    xor_const_hits = []
    watched_set = set(watched_vas)
    for pos in range(w0, w1 - 4):
        if data[pos] in (0xE8, 0xE9):
            va = off_to_va(pe, pos)
            tgt = (va + 5 + struct.unpack_from('<i', data, pos + 1)[0]) & 0xFFFFFFFF
            if tgt in watched_set:
                calls.append({'file_offset': pos, 'va': hex(va), 'target': hex(tgt)})
        val = struct.unpack_from('<I', data, pos)[0]
        if val == 0x0E4BC7E0:
            xor_const_hits.append(pos)
        st = read_ascii_at_va(data, pe, val)
        if st is not None and st not in seen_str:
            seen_str.add(st)
            strings.append({'ref_offset': pos, 'va': hex(val), 'text': st})
    return {
        'window': [w0, w1],
        'strings': strings[:12],
        'watched_calls': calls,
        'xor_0e4bc7e0_hits': xor_const_hits,
    }


def main():
    t0 = time.monotonic()
    data = EXE_PATH.read_bytes()
    assert sha_bytes(data) == EXE_SHA
    pe = parse_pe(data)
    n758 = json.loads(N758_RESULT.read_text(encoding='utf-8'))
    assert n758['source_sha256'] == EXE_SHA

    # 1. Verify all 50 occurrences of 0x1205004
    pat_global = struct.pack('<I', 0x1205004)
    all_global = all_hits(data, pat_global)
    exec_global = [off for off in all_global if (s := find_sec_by_off(pe, off)) and (s['flags'] & 0x20000000)]
    assert all_global == n758['global_refs']
    assert exec_global == n758['global_executable_refs']
    assert len(exec_global) == 50

    cache_dir = HERE / 'cache'
    cache_dir.mkdir(exist_ok=True)

    remaining_contexts = []
    for off in exec_global[16:]:
        sec = find_sec_by_off(pe, off)
        c0 = max(sec['offset'], off - 64)
        c1 = min(sec['offset'] + sec['size'], off + 68)
        raw_slice = data[c0:c1]
        cpath = cache_dir / f'global_{off}.bin'
        cpath.write_bytes(raw_slice)
        wide = scan_window(data, pe, off, half=256)
        remaining_contexts.append({
            'reference_file_offset': off,
            'reference_va': hex(off_to_va(pe, off)),
            'file_interval': [c0, c1],
            'cache': str(cpath.relative_to(HERE)).replace('\\', '/'),
            'cache_sha256': sha_bytes(raw_slice),
            'wide_scan': wide,
        })

    # 2. Scan all executable sections for calls/jumps to 0xb0a590 and all literal pointers to 0xb0a590
    b0_calls = []
    for s in pe['sections']:
        if not (s['flags'] & 0x20000000):
            continue
        for pos in range(s['offset'], s['offset'] + s['size'] - 4):
            if data[pos] in (0xE8, 0xE9):
                va = off_to_va(pe, pos)
                tgt = (va + 5 + struct.unpack_from('<i', data, pos + 1)[0]) & 0xFFFFFFFF
                if tgt == 0xB0A590:
                    b0_calls.append({
                        'file_offset': pos,
                        'va': hex(va),
                        'bytes': data[pos:pos + 5].hex(),
                        'wide_scan': scan_window(data, pe, pos, half=256),
                    })
    b0_ptrs = all_hits(data, struct.pack('<I', 0xB0A590))
    xor_hits = all_hits(data, struct.pack('<I', 0x0E4BC7E0))
    xor_details = [
        {
            'file_offset': off,
            'section': (s['name'] if (s := find_sec_by_off(pe, off)) else None),
            'va': (hex(off_to_va(pe, off)) if find_sec_by_off(pe, off) else None),
        }
        for off in xor_hits
    ]

    # Calibration checks: verify synthetic hit scanner detects known 0x61fe80/0x0e4bc7e0 offsets from N758
    assert 2224941 in xor_hits  # N232 confirmed 0x0e4bc7e0 at file offset 2224941

    all_strings = sorted({st['text'] for ctx in remaining_contexts for st in ctx['wide_scan']['strings']})
    eyes_hits = [s for s in all_strings if any(w in s.lower() for w in ('eye', 'salakieli', 'trigram', 'glyph', 'east', 'west'))]

    result = {
        'schema': 'n778-worldseed-remaining-refs-v1',
        'source': str(EXE_PATH),
        'source_sha256': EXE_SHA,
        'total_0x1205004_exec_refs': len(exec_global),
        'inspected_remaining_count': len(remaining_contexts),
        'remaining_contexts': remaining_contexts,
        'caller_0xb0a590_direct_refs': b0_calls,
        'caller_0xb0a590_pointer_refs': b0_ptrs,
        'xor_0e4bc7e0_all_hits': xor_details,
        'distinct_strings_across_34_windows': all_strings,
        'eye_keyword_string_hits': eyes_hits,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'n758_result': sha_bytes(N758_RESULT.read_bytes()),
            'plan': sha_bytes((HERE / 'PLAN.md').read_bytes()),
            'run': sha_bytes(Path(__file__).read_bytes()),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'inspected_remaining_count': len(remaining_contexts),
        'watched_calls_in_34': [c for ctx in remaining_contexts for c in ctx['wide_scan']['watched_calls']],
        'xor_hits_count': len(xor_details),
        'xor_hits': xor_details,
        'b0a590_direct_calls': len(b0_calls),
        'b0a590_direct_details': [{k: v for k, v in x.items() if k != 'wide_scan'} for x in b0_calls],
        'b0a590_pointer_refs': b0_ptrs,
        'distinct_strings_count': len(all_strings),
        'distinct_strings': all_strings,
        'eye_keyword_string_hits': eyes_hits,
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
