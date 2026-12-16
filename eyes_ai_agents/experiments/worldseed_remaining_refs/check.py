import hashlib
import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    exe = Path(res['source'])
    data = exe.read_bytes()
    assert hashlib.sha256(data).hexdigest() == res['source_sha256']
    assert res['hashes']['n758_result'] == sha(ROOT / 'experiments/placement_boundary_followup/result.json')
    assert res['hashes']['plan'] == sha(HERE / 'PLAN.md')
    assert res['hashes']['run'] == sha(HERE / 'run.py')

    # Independent PE parser
    pe_off = struct.unpack_from('<I', data, 0x3C)[0]
    n_sec = struct.unpack_from('<H', data, pe_off + 6)[0]
    opt_sz = struct.unpack_from('<H', data, pe_off + 20)[0]
    base = struct.unpack_from('<I', data, pe_off + 24 + 28)[0]
    secs = []
    for i in range(n_sec):
        at = pe_off + 24 + opt_sz + 40 * i
        _, rva, size, off = struct.unpack_from('<4I', data, at + 8)
        flags = struct.unpack_from('<I', data, at + 36)[0]
        secs.append((rva, size, off, flags))

    def to_va(off):
        for rva, size, start, _ in secs:
            if start <= off < start + size:
                return base + rva + (off - start)
        raise AssertionError('unmapped')

    # Verify all 50 literal occurrences of 0x1205004 in executable sections
    pat_g = struct.pack('<I', 0x1205004)
    exec_hits = []
    at = 0
    while (at := data.find(pat_g, at)) >= 0:
        if any(start <= at < start + size and (flags & 0x20000000) for _, size, start, flags in secs):
            exec_hits.append(at)
        at += 1
    assert len(exec_hits) == 50 == res['total_0x1205004_exec_refs']
    assert len(res['remaining_contexts']) == 34

    for off, ctx in zip(exec_hits[16:], res['remaining_contexts'], strict=True):
        assert ctx['reference_file_offset'] == off
        assert int(ctx['reference_va'], 16) == to_va(off)
        c0, c1 = ctx['file_interval']
        raw = data[c0:c1]
        cpath = HERE / ctx['cache']
        assert cpath.read_bytes() == raw
        assert hashlib.sha256(raw).hexdigest() == ctx['cache_sha256']

    # Verify all 0x0e4bc7e0 hits
    pat_x = struct.pack('<I', 0x0E4BC7E0)
    xhits = []
    at = 0
    while (at := data.find(pat_x, at)) >= 0:
        xhits.append(at)
        at += 1
    assert [h['file_offset'] for h in res['xor_0e4bc7e0_all_hits']] == xhits

    # Verify all direct E8/E9 calls to 0xb0a590
    b0_hits = []
    for rva, size, start, flags in secs:
        if not (flags & 0x20000000):
            continue
        for pos in range(start, start + size - 4):
            if data[pos] in (0xE8, 0xE9):
                va = to_va(pos)
                tgt = (va + 5 + struct.unpack_from('<i', data, pos + 1)[0]) & 0xFFFFFFFF
                if tgt == 0xB0A590:
                    b0_hits.append(pos)
    assert [x['file_offset'] for x in res['caller_0xb0a590_direct_refs']] == sorted(b0_hits)

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'verified_remaining_34_caches': len(res['remaining_contexts']),
        'xor_hits_count': len(xhits),
        'b0a590_direct_refs_count': len(b0_hits),
        'eye_keyword_string_hits': res['eye_keyword_string_hits'],
        'meaning': 'Independent static PE/byte audit of remaining 34 world-seed refs, 0x0e4bc7e0, and 0xb0a590 refs.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
