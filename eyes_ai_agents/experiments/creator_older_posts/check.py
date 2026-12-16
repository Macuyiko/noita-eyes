"""Offline receipt and independent HTML-stripping audit; not source authentication."""
import hashlib,html,json,re
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'receipt.json').read_bytes())
assert r['code_sha256']==sha((P/'fetch.py').read_bytes())
assert r['plan_sha256']==sha((P/'PLAN.md').read_bytes())
assert r['corpus_sha256']==sha((P.parent.parent/'data/corpus.json').read_bytes())
assert len(r['receipts'])==3
for x in r['receipts']:
    b=(P/x['file']).read_bytes()
    assert x['status']==200 and len(b)==x['size'] and sha(b)==x['sha256']
account=json.loads((P/'account.json').read_bytes())
assert account['acct']=='PetriPurho'
expected=['https://mastodon.gamedev.place/api/v1/accounts/lookup?acct=PetriPurho',
          'https://mastodon.gamedev.place/api/v1/accounts/'+account['id']+'/statuses?limit=40']
statuses=[]
for i in (1,2):
    page=json.loads((P/('page'+str(i)+'.json')).read_bytes())
    assert len(page)==40
    if i==1:expected.append(expected[-1]+'&max_id='+page[-1]['id'])
    statuses.extend(page)
assert [x['url'] for x in r['receipts']]==expected
assert len(statuses)==len(r['posts'])==len({s['id'] for s in statuses})==80
for s,p in zip(statuses,r['posts']):
    assert s['id']==p['id'] and s['created_at']==p['date'] and s.get('url')==p['url']
    t=re.sub(r'<(?:p|br)(?:\s[^>]*)?>','\n',s['content'],flags=re.I)
    t=html.unescape(re.sub(r'<[^>]+>','',t)).strip()
    assert t==p['text'],s['id']
    assert bool(s.get('reblog'))==p['reblog']
    assert len(s.get('media_attachments',[]))==p['media_count']
out=dict(receipt_sha256=sha((P/'receipt.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),items=80,original_items=sum(not p['reblog'] for p in r['posts']),boosts=sum(p['reblog'] for p in r['posts']),oldest=r['posts'][-1]['date'],newest=r['posts'][0]['date'],status='RECEIPTS_AND_EXTRACTION_PASS_NOT_SEMANTIC_AUTHENTICATION')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
