import hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;repo='hansborr/noita-eye-puzzle-scratchpad'
def fetch(url,name):
    req=urllib.request.Request(url,headers={'User-Agent':'Noita-method-inspection','Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(req,timeout=40) as r:body=r.read();status=r.status;final=r.url
    (P/'source'/name).write_bytes(body)
    return {'url':url,'final_url':final,'status':status,'file':name,'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()},json.loads(body)
head,meta=fetch('https://api.github.com/repos/'+repo+'/commits/main','head.json');commit=meta['sha']
tree,info=fetch('https://api.github.com/repos/'+repo+'/git/trees/'+commit+'?recursive=1','tree.json')
receipt={'repo':repo,'commit':commit,'commit_date':meta['commit']['committer']['date'],'objects':[head,tree]}
(P/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(commit,receipt['commit_date'])
for x in info['tree']:
    if any(v in x['path'] for v in ['gak_attack','lymm_deck','hidden_state_solver']):print(x['path'],x.get('size'))
