import concurrent.futures,hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
COMMIT='b36d8775dfaa1dec68702d27484300ebe3870213'
FILES=['cube/cipher.lua','cube/init.lua','wandstreaming/data.lua','wandstreaming/init.lua']
def fetch(name):
    url='https://git.ignore.pl/noita-eyes/plain/'+name+'?id='+COMMIT
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Eyes-source-review/1.0'}),timeout=10) as response:
            b=response.read(131073);assert len(b)<=131072
            out=P/'source'/name;out.parent.mkdir(parents=True,exist_ok=True);assert not out.exists();out.write_bytes(b)
            return dict(path=name,url=url,status=response.status,content_type=response.headers.get('Content-Type'),bytes=len(b),sha256=sha(b),state='READ')
    except Exception as exc:return dict(path=name,url=url,state='UNKNOWN',error=type(exc).__name__+': '+str(exc))
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:files=list(pool.map(fetch,FILES))
    out=dict(requested_commit=COMMIT,files=files,plan_sha256=sha((P/'PLAN.md').read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),
             corpus_sha256=sha((ROOT/'data/corpus.json').read_bytes()),kind='Raw HTTP sources only; no execution or verified Git object identity')
    (P/'receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
