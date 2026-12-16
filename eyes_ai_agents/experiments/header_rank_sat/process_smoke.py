import hashlib,json,sys
from pathlib import Path
from process import supervise
P=Path(__file__).resolve().parent
result=supervise(P,'runtime_hard',[sys.executable,'-X','utf8','-B',str(P/'hard_smoke.py')],.02)
assert result['status']=='UNKNOWN_TIMEOUT' and result['kill_reason']=='SOLVE_BUDGET' and result['entry'] is not None and result['reaped']
out={'result':result,'process_sha256':hashlib.sha256((P/'process.py').read_bytes()).hexdigest(),'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()};(P/'process_smoke.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
