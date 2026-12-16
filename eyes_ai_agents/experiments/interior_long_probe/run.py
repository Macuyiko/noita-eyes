"""Single predetermined longer-budget calibration probe; no target fit."""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'interior_recency'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

out=HERE/'results';out.mkdir(exist_ok=True)
assert not (out/'result.json').exists() and not (out/'input.json').exists()
old=json.loads((PRIOR/'results/plant_0/input.json').read_text())
assert old['wall']==60 and old['deterministic']==30
payload=dict(old,wall=600,deterministic=300)
with (out/'input.json').open('x',encoding='utf-8') as f:json.dump(payload,f,sort_keys=True,separators=(',',':'))
bindings={str(p.relative_to(HERE.parent.parent)):sha(p) for p in [PRIOR/'model.py',PRIOR/'PROTOCOL.md',PRIOR/'results/index.json',PRIOR/'results/plant_0/input.json',PRIOR/'results/plant_0/result.json',PRIOR/'results/plant_0/truth.json']}
with (out/'bindings.json').open('x',encoding='utf-8') as f:json.dump({'prior':bindings,'current':{p:sha(HERE/p) for p in ['PROTOCOL.md','worker.py','run.py']}},f,indent=2)
start=time.monotonic()
process=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(out/'input.json'),str(out/'events.jsonl'),str(out/'progress.log')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
with (out/'live_process.json').open('x',encoding='utf-8') as f:json.dump({'pid':process.pid,'parent_pid':__import__('os').getpid(),'parent_deadline':720,'monotonic_start':start},f)
killed=False
try:stdout,stderr=process.communicate(timeout=720)
except subprocess.TimeoutExpired:
    killed=True;process.kill();stdout,stderr=process.communicate()
elapsed=time.monotonic()-start
(out/'stdout.txt').write_text(stdout,encoding='utf-8');(out/'stderr.txt').write_text(stderr,encoding='utf-8')
fit=json.loads(stdout) if not killed and process.returncode==0 else None
if fit:
    oldfit=json.loads((PRIOR/'results/plant_0/result.json').read_text())['fit']
    assert fit['model_proto_text_sha256']==oldfit['model_proto_text_sha256']
report={'process_elapsed':elapsed,'parent_deadline':720,'kill_requested':killed,'reaped':process.poll() is not None,
        'exitcode':process.returncode,'fit':fit,'actual_target_fits':0,'original_N79_admission_changed':False,
        'hashes':{p:sha(out/p) for p in ['input.json','bindings.json','events.jsonl','progress.log','stdout.txt','stderr.txt']}}
with (out/'result.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print('N80 first probe terminal:',fit['status'] if fit else 'UNKNOWN_OR_ERROR','elapsed',elapsed,flush=True)
