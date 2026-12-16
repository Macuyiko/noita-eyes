import hashlib,json,urllib.request,urllib.parse
from pathlib import Path
from html.parser import HTMLParser
P=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
assert not (P/'receipt.json').exists()
receipts=[]
def get(url,name):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'EyesResearch/1.0 public-source-read'}),timeout=30) as f:
            body=f.read();status=f.status;final=f.url
        (P/name).write_bytes(body)
        receipts.append(dict(url=url,final_url=final,status=status,file=name,size=len(body),sha256=sha(body)))
        return json.loads(body)
    except Exception as e:
        receipts.append(dict(url=url,error=repr(e)));return None
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,d):self.parts.append(d)
    def handle_starttag(self,tag,attrs):
        if tag in ('br','p'):self.parts.append('\n')
def plain(s):
    t=Text();t.feed(s);return ''.join(t.parts).strip()
base='https://mastodon.gamedev.place'
account=get(base+'/api/v1/accounts/lookup?acct=PetriPurho','account.json')
posts=[]
if account and 'id' in account:
    url=base+'/api/v1/accounts/'+urllib.parse.quote(account['id'])+'/statuses?limit=40'
    for page in (1,2):
        statuses=get(url,'page'+str(page)+'.json')
        if not isinstance(statuses,list):break
        for s in statuses:
            posts.append(dict(id=s['id'],url=s.get('url'),date=s['created_at'],text=plain(s['content']),reblog=bool(s.get('reblog')),media_count=len(s.get('media_attachments',[]))))
        if len(statuses)<40:break
        url=base+'/api/v1/accounts/'+urllib.parse.quote(account['id'])+'/statuses?limit=40&max_id='+urllib.parse.quote(statuses[-1]['id'])
out=dict(code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),corpus_sha256=sha((P.parent.parent/'data/corpus.json').read_bytes()),receipts=receipts,posts=posts)
(P/'receipt.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(requests=len(receipts),account_created=account.get('created_at') if account else None,statuses_count=account.get('statuses_count') if account else None,posts=len(posts)),ensure_ascii=False))
for p in posts:print(p['date'],p['url'],p['text'], '[MEDIA NOT INSPECTED]' if p['media_count'] else '')
