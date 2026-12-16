"""Independent byte-level audit of the two unsuccessful entry-anchor gates.

No disassembler is needed: neither gate produced a CFG to audit.
This verifies UNKNOWN, not a named consumer or absence of one.
"""
import hashlib
import json
from pathlib import Path

P = Path(__file__).resolve().parent
R = P.parent.parent
sha = lambda b: hashlib.sha256(b).hexdigest()
initial = json.loads((P / 'result.json').read_text())
api = json.loads((P / 'api_result.json').read_text())
prior_path = P.parent / 'native_alphabet_literals/result.json'
prior = json.loads(prior_path.read_text())
dependencies = [P/'result.json', P/'api_result.json', prior_path]

def bind(result, key, path):
    assert result[key] == sha(path.read_bytes()), (key, str(path))
    dependencies.append(path)

bind(initial, 'corpus_sha256', R/'data/corpus.json')
assert sum(map(len, json.loads((R/'data/corpus.json').read_text())['full'].values())) == 1036
bind(initial, 'prior_sha256', prior_path)
bind(initial, 'code_sha256', P/'run.py')
bind(initial, 'plan_sha256', P/'PLAN.md')
bind(api, 'initial_result_sha256', P/'result.json')
bind(api, 'prior_sha256', prior_path)
bind(api, 'code_sha256', P/'api_anchor.py')
bind(api, 'protocol_sha256', P/'API_ANCHOR_PLAN.md')
assert (P/'result_initial_prologue.json').read_bytes() == (P/'result.json').read_bytes()
assert (P/'run_initial_prologue.py').read_bytes() == (P/'run.py').read_bytes()

def occurrences(data, needle):
    # Independent sliding-byte comparison, including overlapping occurrences.
    return [p for p in range(len(data)-len(needle)+1)
            if data[p:p+len(needle)] == needle]

for im, ar, old in zip(initial['images'], api['images'], prior['records'], strict=True):
    path = Path(im['path'])
    data = path.read_bytes()
    dependencies.append(path)
    assert sha(data) == im['sha256'] == ar['sha256'] == old['sha256']
    pe = int.from_bytes(data[60:64], 'little')
    base = int.from_bytes(data[pe+24+28:pe+24+32], 'little')
    assert base == im['image_base']
    sections = old['sections']  # N261 audited section table; recheck below.
    start = pe + 24 + int.from_bytes(data[pe+20:pe+22], 'little')
    assert len(sections) == int.from_bytes(data[pe+6:pe+8], 'little')
    for i, s in enumerate(sections):
        at = start + 40*i
        assert data[at:at+8].rstrip(b'\0').decode() == s['name']
        for field, off in [('virtual_address',12), ('raw_size',16), ('raw_start',20), ('flags',36)]:
            assert int.from_bytes(data[at+off:at+off+4], 'little') == s[field]
    def va(offset):
        s = next(s for s in sections if s['raw_start'] <= offset < s['raw_start']+s['raw_size'])
        return base+s['virtual_address']+offset-s['raw_start']
    def executable(address):
        return any(s['flags'] & 0x20000000 and base+s['virtual_address'] <= address < base+s['virtual_address']+s['raw_size'] for s in sections)
    at = im['string_file_offset']
    assert data[at:at+64] == b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789\0'
    assert va(at) == im['string_va']
    pointers = occurrences(data, im['string_va'].to_bytes(4, 'little'))
    assert pointers == im['all_pointer_offsets'] and len(pointers) <= 16
    assert im['uninspected'] == 0 and len(im['references']) == len(pointers)
    for ref, pos in zip(im['references'], pointers, strict=True):
        assert ref['pointer_file_offset'] == pos and ref['status'] == 'UNKNOWN_NO_PROLOGUE'
        assert executable(va(pos))
        assert b'\x55\x8b\xec' not in data[max(0,pos-512):pos]
    names = occurrences(data, b'GuiTextInput\0')
    assert len(names) == len(ar['name_references'])
    pair_count = 0
    for name, row in zip(names, ar['name_references'], strict=True):
        name_va = va(name)
        refs = occurrences(data, name_va.to_bytes(4, 'little'))
        assert row == dict(name_offset=name, name_va=name_va, pointers=refs, uninspected=0)
        assert len(refs) <= 16
        # Enumerate every adjacent-push pair in each fixed reference window.
        for ref in refs:
            for start in range(max(0,ref-6), ref+1):
                if data[start] != 0x68 or data[start+5] != 0x68:
                    continue
                a = int.from_bytes(data[start+1:start+5], 'little')
                b = int.from_bytes(data[start+6:start+10], 'little')
                if ref == start+1 and a == name_va and executable(b):
                    pair_count += 1
                if ref == start+6 and b == name_va and executable(a):
                    pair_count += 1
    assert pair_count == 0 and ar['candidates'] == []

doc = Path(api['documentation']['path'])
dependencies.append(doc)
assert sha(doc.read_bytes()) == api['documentation']['sha256']
lines = doc.read_text(encoding='utf-8-sig').splitlines()
assert api['documentation']['excerpt'] == [dict(line=i+1,text=s) for i,s in enumerate(lines) if s.startswith('GuiTextInput(')]
receipt = dict(status='PASS', conclusion='Consumer remains UNKNOWN under both fixed entry-anchor gates',
    checker_sha256=sha(Path(__file__).read_bytes()),
    dependencies={str(p):sha(p.read_bytes()) for p in dependencies})
(P/'audit.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(receipt['status']+': '+receipt['conclusion'])
