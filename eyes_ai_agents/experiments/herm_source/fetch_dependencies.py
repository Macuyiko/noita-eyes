"""Two explicitly allowed dependencies, fetched as inert text only."""
import hashlib,json,sys,time,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent;REF='f5b9bbd680499302321e83633f4051ac0e85252d'
name=sys.argv[1];assert name in ['wadsworth.lua','hermetic.lua']
href=f'/noita-eyes/plain/{name}?id={REF}';assert href in (HERE/'tree.html').read_text();url='https://git.ignore.pl'+href
events=HERE/'requests.jsonl';previous=[json.loads(s) for s in events.read_text().splitlines()];assert len(previous)+2<8 and not (HERE/(name+'.txt')).exists()
start=time.monotonic();record=dict(file=name+'.txt',url=url,attempt=len(previous)+3,transport='urllib HTTPS default trust',script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
try:
    with urllib.request.urlopen(url,timeout=20) as response:
        body=response.read(2000001);assert len(body)<=2000000
        record.update(status=response.status,final_url=response.url,headers=dict(response.headers),bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
    (HERE/(name+'.txt')).write_bytes(body)
except Exception as exc:record.update(status='FAILED',error_type=type(exc).__name__,error=str(exc))
record['seconds']=time.monotonic()-start
with events.open('a',encoding='utf-8') as f:f.write(json.dumps(record)+'\n')
print(json.dumps(record,indent=2));sys.exit(0 if record['status']==200 else 1)
