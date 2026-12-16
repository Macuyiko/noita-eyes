"""Fetch exactly one commit object and the two defining files at that commit."""
import concurrent.futures,hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;CACHE=P/'source'
histories=[json.loads((CACHE/f'history_{i}.json').read_bytes()) for i in range(2)]
assert all(len(h)==1 for h in histories)
commit=histories[0][0]['sha'];assert histories[1][0]['sha']==commit
items=[('commit.json',f'https://api.github.com/repos/mvelzel/eye-vibe/git/commits/{commit}'),
       ('initials.py.txt',f'https://raw.githubusercontent.com/mvelzel/eye-vibe/{commit}/src/eye_mystery/initials.py'),
       ('marker_bwt.py.txt',f'https://raw.githubusercontent.com/mvelzel/eye-vibe/{commit}/src/eye_mystery/marker_bwt.py')]
def get(item):
    name,url=item
    request=urllib.request.Request(url,headers={'User-Agent':'eyes-research-readonly','Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(request,timeout=25) as response:
        raw=response.read(500001);assert len(raw)<=500000;status=response.status
    (CACHE/name).write_bytes(raw)
    return dict(file=name,url=url,status=status,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:receipts=list(pool.map(get,items))
(P/'checkpoint_receipt.json').write_text(json.dumps(dict(commit=commit,files=receipts),indent=2)+'\n')
metadata=json.loads((CACHE/'commit.json').read_bytes())
print(json.dumps(dict(commit=commit,parents=metadata['parents'],committer=metadata['committer'],message=metadata['message'],files=receipts),indent=2))
