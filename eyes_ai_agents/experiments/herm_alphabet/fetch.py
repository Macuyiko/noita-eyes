import hashlib,json,time,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
url='https://git.ignore.pl/noita-eyes/plain/alphabets.lua?id=f5b9bbd680499302321e83633f4051ac0e85252d'
events=HERE/'requests.jsonl';previous=[json.loads(s) for s in events.read_text().splitlines()] if events.exists() else [];assert len(previous)<2 and not (HERE/'alphabets.lua.txt').exists()
start=time.monotonic();record=dict(url=url,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),transport='urllib HTTPS default trust')
try:
    with urllib.request.urlopen(url,timeout=20) as response:
        body=response.read(200001);assert len(body)<=200000
        record.update(status=response.status,final_url=response.url,headers=dict(response.headers),bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
    (HERE/'alphabets.lua.txt').write_bytes(body)
except Exception as exc:record.update(status='FAILED',error_type=type(exc).__name__,error=str(exc))
record['seconds']=time.monotonic()-start
with events.open('a') as f:f.write(json.dumps(record)+'\n')
print(json.dumps(record,indent=2))
raise SystemExit(0 if record['status']==200 else 1)
