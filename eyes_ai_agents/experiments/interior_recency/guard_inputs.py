"""Supplemental real-validator negatives; no native calls or result changes."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
out=HERE/'results'
raw=json.loads((ROOT/'data/corpus.json').read_text())['full']
truth=json.loads((out/'plant_0/truth.json').read_text())
payload=json.loads((out/'plant_0/input.json').read_text())


def validate(corpus,input_object):
    assert list(map(len,corpus.values()))==[99,103,118,102,137,124,119,120,114]
    assert sum(map(len,corpus.values()))==1036
    assert set(input_object)=={'rows','n','cap','seed','wall','deterministic'}
    assert input_object['rows']==[r[:2*len(r)//3] for r in truth['rows']]
    assert sum(map(len,input_object['rows']))==688
    assert (input_object['n'],input_object['cap'],input_object['wall'],input_object['deterministic'])==(83,26,60,30)


validate(raw,payload)
bad_raw=json.loads(json.dumps(raw));bad_raw['W1'].pop()
bad_payload=json.loads(json.dumps(payload));bad_payload['rows'][0].append(truth['rows'][0][66])
for corpus,data in [(bad_raw,payload),(raw,bad_payload)]:
    try:validate(corpus,data)
    except AssertionError:pass
    else:raise AssertionError('damaged real input accepted')
report={'status':'PASS','real_validator_negatives':2,'cases':['missing canonical W1 cell','actual suffix cell appended to prefix payload'],
        'note':'Original checker second mutation only asserted changed length; this supplement actually invokes rejecting validators. No recovery result changes.',
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
with (out/'input_guards.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print('PASS: real missing-cell and suffix-contaminated payloads rejected by validators.')
