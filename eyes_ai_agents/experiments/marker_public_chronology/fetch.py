"""Bounded read-only public GitHub metadata; never execute downloaded files."""
import datetime,hashlib,json,urllib.parse,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;CACHE=P/'source';CACHE.mkdir(exist_ok=True)
BASE='https://api.github.com/repos/mvelzel/eye-vibe/'
paths=['src/eye_mystery/initials.py','src/eye_mystery/marker_bwt.py']
receipt=[]
for i,path in enumerate(paths):
    url=BASE+'commits?'+urllib.parse.urlencode(dict(path=path,per_page=10))
    request=urllib.request.Request(url,headers={'User-Agent':'eyes-research-readonly','Accept':'application/vnd.github+json'})
    try:
        with urllib.request.urlopen(request,timeout=25) as response:
            raw=response.read(500001);assert len(raw)<=500000
            status=response.status;headers={k:response.headers.get(k) for k in ['ETag','Link','Date','X-RateLimit-Remaining']}
        filename=f'history_{i}.json';(CACHE/filename).write_bytes(raw)
        data=json.loads(raw);assert isinstance(data,list)
        receipt.append(dict(url=url,file=filename,status=status,headers=headers,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
        print(json.dumps(dict(path=path,has_more=bool(headers['Link']),commits=[dict(sha=c['sha'],date=c['commit']['committer']['date'],subject=c['commit']['message'].splitlines()[0]) for c in data])))
    except Exception as exc:
        receipt.append(dict(url=url,error=type(exc).__name__+': '+str(exc)));print(receipt[-1])
(P/'receipt.json').write_text(json.dumps(dict(fetched_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=receipt),indent=2)+'\n')
