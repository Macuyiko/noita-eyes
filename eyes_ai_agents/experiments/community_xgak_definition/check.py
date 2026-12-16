import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
receipt=json.loads((P/'receipt.json').read_bytes());corpus=json.loads((R/'data/corpus.json').read_bytes())
assert receipt['corpus_sha256']==sha((R/'data/corpus.json').read_bytes()) and receipt['corpus_cells']==sum(map(len,corpus['full'].values()))==1036
assert receipt['code_sha256']==sha((P/'run.py').read_bytes()) and receipt['plan_sha256']==sha((P/'PLAN.md').read_bytes())
assert receipt['distinct_primary_pages']==len({s['url'] for s in receipt['sources']})==5 and receipt['primary_open_requests']==6 and len(receipt['queries'])==4
assert receipt['corpus_fits']==0 and not receipt['source_executed'] and not receipt['remote_actions']
assert all(s['url'].startswith('https://github.com/Lymm37/eye-messages/wiki') for s in receipt['sources'])
for file,digest in receipt['caches'].items():assert sha((P/file).read_bytes())==digest
for source in receipt['sources']:
    data=(P/source['cache']).read_bytes();text=data.decode();assert len(data)==source['cache_bytes'] and sha(data)==source['cache_sha256']
    assert source['date'] in text and all(anchor in text for anchor in source['anchors'])
    assert source['kind']=='rendered_web_tool_text_not_raw_HTTP'
# Check relevant passages as prose assertions, not just isolated keyword counts.
definitions=(P/'definitions.txt').read_text(encoding='utf-8')
assert 'Every plaintext letter has to have a fixed permutation' in definitions
assert 'fixed position in the deck to output' in definitions
assert 'This is a work in progress' in (P/'home.txt').read_text(encoding='utf-8')
assert set(receipt['not_identified'])=={'actual Eyes plaintext alphabet','actual Eyes update permutations','actual Eyes output heads','actual Eyes initial-state/header policy','actual Eyes language'}
result=dict(status='PASS_SOURCE_BINDING_AND_SCOPE',receipt_sha256=sha((P/'receipt.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),pages=5,corpus_fits=0)
(P/'check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
