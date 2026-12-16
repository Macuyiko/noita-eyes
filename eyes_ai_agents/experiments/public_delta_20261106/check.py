"""Receipt audit only; third-party cryptanalytic claims remain unaudited."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'receipt.json').read_text())
assert r['code_sha256']==sha((P/'fetch.py').read_bytes())
assert r['prior_review_sha256']==sha((R/'experiments/public_evidence_refresh/report.json').read_bytes())
assert r['corpus_sha256']==sha((R/'data/corpus.json').read_bytes())=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
assert sum(map(len,json.loads((R/'data/corpus.json').read_text())['full'].values()))==1036
assert len(r['receipts'])==9 and len({x['url'] for x in r['receipts']})==9
for item in r['receipts']:
    assert item['status']==200
    data=(P/item['name']).read_bytes();assert len(data)==item['bytes'] and sha(data)==item['sha256']
assert len(r['heads'])==4
for head in r['heads']:
    cached=json.loads((P/(head['repo'].replace('/','_')+'_head.json')).read_bytes())[0]
    assert head==dict(repo=head['repo'],sha=cached['sha'],committer_date=cached['commit']['committer']['date'],message=cached['commit']['message'].splitlines()[0],url=cached['html_url'])
    assert head['committer_date']<'2026-11-04T00:00:00Z'
for name,repo in [('mvelzel_readme.txt','mvelzel/eye-vibe'),('wall_freeze.txt','mvelzel/eye-vibe'),('wall_results.txt','mvelzel/eye-vibe'),('trapperl_findings.txt','trapperl/noita-eye-puzzle'),('hansborr_readme.txt','hansborr/noita-eye-puzzle-scratchpad')]:
    item=next(x for x in r['receipts'] if x['name']==name);head=next(x for x in r['heads'] if x['repo']==repo)
    assert '/'+repo+'/'+head['sha']+'/' in item['url']
assert 'Status: **unsolved**' in (P/'trapperl_findings.txt').read_text(encoding='utf-8')
assert 'The puzzle is unsolved' in (P/'hansborr_readme.txt').read_text(encoding='utf-8')
assert 'does **not** claim a plaintext' in (P/'mvelzel_readme.txt').read_text(encoding='utf-8')
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),receipt_sha256=sha((P/'receipt.json').read_bytes()),notes_sha256=sha((P/'NOTES.md').read_bytes()),cached_objects=9,heads=4,scope='Current retrieval-byte and summary verification only; no independent validation of external experiments, chronology, unchanged historical heads or creator provenance')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
