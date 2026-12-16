"""Body/full coordinate and inherited-control checks before N83 fitting."""
import collections
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

raw=json.loads((ROOT/'data/corpus.json').read_text())['full']
assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
assert list(map(len,raw.values()))==[99,103,118,102,137,124,119,120,114]
assert sum(map(len,raw.values()))==1036 and len(raw['W1'])==103 and len(raw['W1'][1:])==102 and len(raw['W1'][1:-10])==92
assert all(row[1]==66 for row in raw.values())
prep_path=ROOT/'experiments/interior_actual_probe/results/preparation.json'
prep=json.loads(prep_path.read_text())
assert sum(len(row[1:]) for row in raw.values())==1027 and sum(len(row[1:-10]) for row in raw.values())==937
assert sum(len(row[-10:]) for row in raw.values())==90
for c in prep['controls']:
    for name,row in raw.items():
        changed=c['raw'][name]
        assert row[:3]==changed[:3]
        assert collections.Counter(row[1:])==collections.Counter(changed[1:])
        assert collections.Counter(row[1:-10])==collections.Counter(changed[1:-10])
        assert collections.Counter(row[-10:])==collections.Counter(changed[-10:])
        assert all(a!=b for a,b in zip(changed[1:],changed[2:]))
source_path=ROOT/'experiments/quin_metric_sources/sources/A06.body'
receipt=json.loads((ROOT/'experiments/quin_metric_sources/receipt_3.json').read_text())
assert sha(source_path)==receipt['acquisitions'][0]['sha256']
source=source_path.read_text(encoding='utf-8')
assert 'msgs=[v[1:] for v in eyes.values()]' in source and 'solve(msgs,k,30,timeout)' in source
assert 'm.Add(sum(isslot)<=smax)' in source and 'isslot[k]' not in source
report={'status':'PASS','canonical_cells':1036,'body_cells':1027,'training_cells':937,'suffix_cells':90,
        'excluded_first_symbols':{n:row[0] for n,row in raw.items()},'common_first_body':66,
        'controls':16,'preparation_sha256':sha(prep_path),'source_sha256':sha(source_path),
        'checker_sha256':sha(__file__),'first_symbol_function_established':False}
out=HERE/'results';out.mkdir(exist_ok=True)
with (out/'views.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print('PASSfull1036/body1027/train937/suffix90;W1full103/body102/train92;16body-preservingcontrols.')
