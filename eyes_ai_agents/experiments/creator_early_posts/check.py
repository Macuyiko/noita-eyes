import hashlib,html,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;OLD=P.parent/'creator_older_posts'
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'receipt.json').read_bytes())
for field,path in [('code_sha256',P/'fetch.py'),('plan_sha256',P/'PLAN.md'),('prior_receipt_sha256',OLD/'receipt.json'),('account_sha256',OLD/'account.json'),('corpus_sha256',P.parent.parent/'data/corpus.json')]:assert r[field]==sha(path.read_bytes())
account=json.loads((OLD/'account.json').read_bytes());prior=json.loads((OLD/'receipt.json').read_bytes())
oldest=prior['posts'][-1]['id'];allposts=[]
assert len(r['receipts'])==3
for receipt in r['receipts']:
    expected='https://mastodon.gamedev.place/api/v1/accounts/'+account['id']+'/statuses?limit=40&exclude_reblogs=true&max_id='+oldest
    assert receipt['url']==expected and receipt['status']==200
    raw=(P/receipt['file']).read_bytes()
    assert sha(raw)==receipt['sha256'] and len(raw)==receipt['size']
    ss=json.loads(raw);assert len(ss)==40
    for s in ss:
        assert not s.get('reblog') and int(s['id'])<int(oldest)
        text=html.unescape(re.sub('<[^>]+>','',re.sub(r'<(?:p|br)(?:\s[^>]*)?>','\n',s['content'],flags=re.I))).strip()
        allposts.append(dict(id=s['id'],url=s.get('url'),date=s['created_at'],text=text,media_count=len(s.get('media_attachments',[]))))
    oldest=ss[-1]['id']
assert allposts==r['posts'] and len({p['id'] for p in allposts})==120
assert not ({p['id'] for p in allposts}&{p['id'] for p in prior['posts']})
out=dict(receipt_sha256=sha((P/'receipt.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),posts=120,newest=allposts[0]['date'],oldest=allposts[-1]['date'],status='RECEIPT_AND_EXTRACTION_PASS_NOT_SEMANTIC_AUTHENTICATION')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
