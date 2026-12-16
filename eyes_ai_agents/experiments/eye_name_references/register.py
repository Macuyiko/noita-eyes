import csv, hashlib, io, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ledger = ROOT / 'ledger.csv'
manifest = ROOT / 'SHA256SUMS.txt'
before = ledger.read_bytes()
pins = manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id'] == 'N121'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
a = json.loads((HERE / 'audit.json').read_text())
assert a['status'] == 'PASS_BOUNDED_NAME_CONTEXTS'
assert a['literal_pointer_references'] == 16 and a['prologue_contexts'] == 8
assert a['callback_associations'] == 0 and a['exact_documentation_hits'] == 0
for field, name in [('probe_sha256', 'probe.json'), ('contexts_sha256', 'contexts.json'), ('code_sha256', 'check.py')]:
    assert a[field] == sha(HERE / name)
entry = ['N122', 'Bounded two-literal installed-binary source-context lookup', 'OBSERVED',
         'Two eye-themed phrases each4refs/image/16total;rawlength-specifiedstringpushes in8prologuecontexts alongside GameStats/GameStreaks and stats/streaksXMLpaths. Two suppliedLuaAPI docs exacthits0;callbackassociations0/calleegateclosed. 8192cachedbytes/682rawinstructionrecords/PE+allrefs+8contexts+3damages independentPASS. No gameexec/calleetrace/savefiles/crypto-key-IV semantics/globalabsence/authenticatedbuild claim. Sourcecontext only/notEyeskey;full1036corpusunchanged/no mechanism/plaintext/language/solution. AuditSHA256' + sha(HERE / 'audit.json') + '.',
         'experiments/eye_name_references/RESULTS.md',
         'Independent construction evidence or separately calibrated identifying inference; not eye-themed strings as Eyes keys or bounded stats contexts as proof of no indirect reuse.']
buf = io.StringIO(newline='')
csv.writer(buf, lineterminator='\r\n').writerow(entry)
after = before + buf.getvalue().encode()
old = hashlib.sha256(before).hexdigest().encode()
new = hashlib.sha256(after).hexdigest().encode()
updated = []
count = 0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(old + b'  ')
        line = new + line[64:]
        count += 1
    updated.append(line)
assert count == 1 and ledger.read_bytes() == before and manifest.read_bytes() == pins
ledger.write_bytes(after)
manifest.write_bytes(b''.join(updated))
print('N122 source contexts recorded; no cipher-key claim.')
