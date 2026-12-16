import hashlib,json,urllib.request,urllib.parse
from pathlib import Path
from html.parser import HTMLParser
P=Path(__file__).resolve().parent; OLD=P.parent/'creator_older_posts'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert not (P/'receipt.json').exists()
account=json.loads((OLD/'account.json').read_bytes());old=json.loads((OLD/'receipt.json').read_bytes())
oldest=old['posts'][-1]['id'];receipts=[];posts=[]
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,d):self.parts.append(d)
    def handle_starttag(self,t,a):
        if t in ('p','br'):self.parts.append('\n')
for page in range(1,4):
    url='https://mastodon.gamedev.place/api/v1/accounts/'+urllib.parse.quote(account['id'])+'/statuses?limit=40&exclude_reblogs=true&max_id='+urllib.parse.quote(oldest)
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'EyesResearch/1.0 public-source-read'}),timeout=30) as f:
            b=f.read();status=f.status;final=f.url
        name='page'+str(page)+'.json';(P/name).write_bytes(b)
        receipts.append(dict(url=url,final_url=final,status=status,file=name,size=len(b),sha256=sha(b)))
        ss=json.loads(b)
    except Exception as e:receipts.append(dict(url=url,error=repr(e)));break
    for s in ss:
        assert not s.get('reblog')
        t=Text();t.feed(s['content'])
        posts.append(dict(id=s['id'],url=s.get('url'),date=s['created_at'],text=''.join(t.parts).strip(),media_count=len(s.get('media_attachments',[]))))
    if len(ss)<40:break
    oldest=ss[-1]['id']
out=dict(code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),prior_receipt_sha256=sha((OLD/'receipt.json').read_bytes()),account_sha256=sha((OLD/'account.json').read_bytes()),corpus_sha256=sha((P.parent.parent/'data/corpus.json').read_bytes()),receipts=receipts,posts=posts)
(P/'receipt.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('REQUESTS',len(receipts),'POSTS',len(posts))
for p in posts:print(p['date'],p['url'],p['text'],'[MEDIA UNREVIEWED]' if p['media_count'] else '')
