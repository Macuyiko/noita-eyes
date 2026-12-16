"""Check exact planted satisfiability and the recovered decks by independent replay."""
import hashlib
import importlib.util
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT/'experiments/naugam_binary_cnf'
spec = importlib.util.spec_from_file_location('independent',BASE/'check.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
meta = json.loads((BASE/'control_meta.json').read_text())
source = json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_text())
truth = audit.evaluate(meta,source['key'])
base = (BASE/'control.cnf').read_bytes()
assert audit.clauses(BASE/'control.cnf',truth) == 3116017
header,body = base.split(b'\n',1)
for file in ['result.json','calibrate12.json']:
    result = json.loads((HERE/file).read_text())
    for rec in result['records']:
        pins = rec['pins']
        assert all(bool(truth[abs(lit)])==(lit>0) for lit in pins)
        h = hashlib.sha256()
        h.update(header[:header.rfind(b' ')+1]+str(3116017+len(pins)).encode()+b'\n')
        h.update(body)
        h.update(b'\n')
        for lit in pins:
            h.update(f'{lit} 0\n'.encode())
        assert h.hexdigest()==rec['cnf_sha256']
for row,inputs in zip(source['rows'],source['inputs'],strict=True):
    deck = source['key'].copy()
    for card,head in zip(row,inputs,strict=True):
        assert 0<=head<41 and deck[head]==card
        j = (head+33)%83
        deck[head],deck[j]=deck[j],deck[head]
        deck=deck[-8:]+deck[:-8]
direct = json.loads((HERE/'direct.json').read_text())
for n in ('4','8','12'):
    assert direct[n]['keys']==[source['key']] and direct[n]['exhaustive']
files = [HERE/n for n in ('run.py','direct.py','check.py','result.json','calibrate12.json','direct.json','placement.json','placement.py')]
files.extend([ROOT/'data/corpus.json',ROOT/'experiments/naugam_eager_cnf/source.json',BASE/'control_meta.json',BASE/'control.cnf'])
(HERE/'audit.json').write_text(json.dumps(dict(passed=True, source_key_sha256=source['key_sha256'], source_output_cells=sum(map(len,source['rows'])), hashes={str(f.relative_to(ROOT)):audit.sha(f) for f in files}),indent=2))

