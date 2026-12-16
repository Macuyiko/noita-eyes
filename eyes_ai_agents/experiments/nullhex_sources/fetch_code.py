"""Same-URL inert HTTPS fallback; do not execute repository code."""
import hashlib,json,sys,time,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
name=sys.argv[1];assert name in ['support_min.py','iso_relax.py'];url='https://github.com/Null-H3x/Eyes/blob/main/eyeforward/'+name
events=HERE/'requests.jsonl';previous=[json.loads(s) for s in events.read_text().splitlines()] if events.exists() else [];assert len(previous)+6<8 and not (HERE/(name+'.html')).exists();start=time.monotonic();rec=dict(url=url,attempt=7+len(previous),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),transport='urllib HTTPS default trust')
try:
    with urllib.request.urlopen(url,timeout=20) as response:
        body=response.read(3000001);assert len(body)<=3000000
        rec.update(status=response.status,final_url=response.url,headers=dict(response.headers),bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),file=name+'.html')
    (HERE/(name+'.html')).write_bytes(body)
except Exception as exc:rec.update(status='FAILED',error_type=type(exc).__name__,error=str(exc))
rec['seconds']=time.monotonic()-start
with events.open('a') as f:f.write(json.dumps(rec)+'\n')
print(json.dumps({k:v for k,v in rec.items() if k!='headers'},indent=2));raise SystemExit(0 if rec['status']==200 else 1)
