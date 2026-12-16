import hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent
def fetch(url,name):
    request=urllib.request.Request(url,headers={'User-Agent':'Eyes-local-method-review','Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(request,timeout=30) as response:data=response.read();status=response.status;final=response.url
    (P/name).write_bytes(data);return json.loads(data),dict(url=url,final_url=final,status=status,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
commits,a=fetch('https://api.github.com/repos/doranchak/azdecrypt/commits?per_page=1','commit.json');commit=commits[0];sha=commit['sha'];tree,b=fetch('https://api.github.com/repos/doranchak/azdecrypt/git/trees/'+sha+'?recursive=1','tree.json')
assert not tree.get('truncated');record=dict(repository='doranchak/azdecrypt',commit=sha,commit_tree=commit['commit']['tree']['sha'],manifest_tree=tree['sha'],requests=[a,b]);(P/'metadata_receipt.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,indent=2))
for item in tree['tree']:
    name=item['path'];lower=name.lower()
    if any(s in lower for s in ['readme','.bas','.bi','english','ngram','n-gram']):print(json.dumps({k:item[k] for k in ('path','type','sha','size') if k in item}))
