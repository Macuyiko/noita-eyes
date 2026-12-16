"""Bounded read-only HTTPS acquisition. Never executes acquired source."""
import concurrent.futures
import datetime
import hashlib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def fetch(item):
    sid,url=item
    folder=HERE/'sources';folder.mkdir(exist_ok=True)
    path=folder/(sid+'.body')
    assert not path.exists()
    row={'id':sid,'requested_url':url,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaResearch/1.0 read-only bounded source audit'}),timeout=30)
    except urllib.error.HTTPError as e: response=e
    except Exception as e:
        row.update(status=None,error_type=type(e).__name__,error=str(e),body=None)
        return row
    with response:
        data=response.read()
        with path.open('xb') as f:f.write(data)
        row.update(status=response.code,final_url=response.geturl(),headers=dict(response.headers.items()),
                   body=path.relative_to(ROOT).as_posix(),bytes=len(data),sha256=sha(path))
    return row


def main():
    discovery=json.loads((HERE/'discovery.json').read_text())
    tasks=[(r['id'],r['url']) for r in discovery['selections']] if len(sys.argv)==1 else json.loads(Path(sys.argv[1]).read_text())
    old=list(HERE.glob('receipt_*.json'))
    used=[a for p in old for a in json.loads(p.read_text())['acquisitions']]
    assert len(used)+len(tasks)<=6
    assert len({i for i,u in tasks})==len(tasks) and not {r['id'] for r in used}.intersection(i for i,u in tasks)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: rows=list(pool.map(fetch,tasks))
    report={'scope':'Explicit HTTPS acquisitions, ordinary redirects possible; no external code execution',
            'acquisitions':rows,'hashes':{p:sha(HERE/p) for p in ['PROTOCOL.md','discovery.json','acquire.py']}}
    with (HERE/f'receipt_{len(old)+1}.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    for r in rows:print(r['id'],r['status'],r.get('bytes'),r.get('error'))


if __name__=='__main__':main()
