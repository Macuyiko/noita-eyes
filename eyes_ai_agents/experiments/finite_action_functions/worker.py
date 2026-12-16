import hashlib,json,sys,time
from pathlib import Path
import z3
from encoding import solve,BuildLimit
P=Path(__file__).resolve().parent;name=sys.argv[1];jobpath=P/(name+'.job.json');job=json.loads(jobpath.read_bytes());start=time.monotonic()
assert z3.get_version_string()=='4.15.3' and not (P/(name+'.result.json')).exists()
try:result=solve(job,P/(name+'.smt2'))
except BuildLimit as e:result=dict(status='UNKNOWN_BUILD_LIMIT',reason=str(e))
except z3.Z3Exception as e:result=dict(status='UNKNOWN_Z3_EXCEPTION',reason=str(e))
result.update(job_sha256=hashlib.sha256(jobpath.read_bytes()).hexdigest(),z3_version=z3.get_version_string(),worker_seconds=time.monotonic()-start)
(P/(name+'.result.json')).write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ('permutations','inverses','frames','frame_inverses','initials')}),flush=True)
