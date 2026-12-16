"""Read-only receipt and exact snapshot check, no foreign module execution."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
receipt=json.loads((P/'receipt.json').read_bytes());checkpoint=json.loads((P/'checkpoint_receipt.json').read_bytes())
for item in receipt['files']+checkpoint['files']:
    assert item['status']==200
    raw=(P/'source'/item['file']).read_bytes()
    assert len(raw)==item['bytes'] and sha(raw)==item['sha256']
histories=[json.loads((P/'source'/f'history_{i}.json').read_bytes()) for i in range(2)]
assert all(len(h)==1 and h[0]['sha']==checkpoint['commit'] for h in histories)
assert all(not item['headers']['Link'] for item in receipt['files'])
metadata=json.loads((P/'source/commit.json').read_bytes())
assert metadata['sha']==checkpoint['commit'] and metadata['parents']==[]
assert metadata['message']=='Initial eye mystery research checkpoint'
assert metadata['committer']['date']=='2026-07-21T16:26:06Z'
for name in ('initials','marker_bwt'):
    assert (P/'source'/f'{name}.py.txt').read_bytes()==(ROOT/'experiments/marker_trail/source'/f'{name}.py').read_bytes()
initial=(P/'source/initials.py.txt').read_text();bwt=(P/'source/marker_bwt.py.txt').read_text()
assert 'def perfect_successor_rotation' in initial and '== digits[order[index + 1]][1] + 1' in initial
assert 'def marker_last_column' in bwt and '"!Fi"' in bwt
corpus=(ROOT/'data/corpus.json').read_bytes();assert sum(map(len,json.loads(corpus)['full'].values()))==1036
result=dict(corpus_sha256=sha(corpus),corpus_usage='Full corpus hash/count checked only; no payload analysis or fitting.',
            history_commit=checkpoint['commit'],reported_committer_date=metadata['committer']['date'],
            parent_count=0,defining_files_first_recorded_together=True,exact_Fi_already_in_checkpoint=True,
            defining_bytes_match_previous_N248_snapshots=True,
            receipt_sha256=sha((P/'receipt.json').read_bytes()),checkpoint_receipt_sha256=sha((P/'checkpoint_receipt.json').read_bytes()),
            code_sha256={f:sha((P/f).read_bytes()) for f in ('fetch.py','checkpoint.py','check.py')},
            finding='Public reachable path history starts with both trail rule and explicit !Fi criterion already present. Cannot establish the rule was frozen before observing !Fi. Commit dates are metadata, not independently authenticated discovery/publication times.')
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
