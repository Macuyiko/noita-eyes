import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads((OUT/'report.json').read_text());texts=[]
for f,h in r['transcript_hashes'].items():
    assert sha(OUT/f)==h;s=json.loads((OUT/f).read_text());assert isinstance(s,str);texts.append(s)
assert sha(HERE/'PROTOCOL.md')==r['protocol_sha256'] and sha(HERE/'record.py')==r['recorder_sha256']
assert len(r['search_queries'])==4 and r['unique_primary_pages']==4 and r['open_requests']==10 and len({p['url'] for p in r['pages']})==4
for p in r['pages']:assert p['url'] in texts[1]
for anchor in r['literal_anchors'].values():assert anchor in '\n'.join(texts)
assert not r['usable_full_decoder_found'] and not r['authenticated_creator_construction_found'] and r['actual_cipher_fits']==0 and not r['foreign_execution'] and not r['solution_claim']
assert r['lead']['status']=='UNVERIFIED_FOLLOWUP_NOT_OPENED_IN_N96'
assert r['corpus_sha256']==sha(HERE.parents[1]/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
audit=dict(status='PASS',report_sha256=sha(OUT/'report.json'),checker_sha256=sha(__file__),literal_anchor_count=len(r['literal_anchors']),
           limitation='Offline integrity/bounded-scope/literal-context check only; not source claims, HTTP authenticity, complete repository audit or public solve status.')
with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
print(json.dumps(audit))
