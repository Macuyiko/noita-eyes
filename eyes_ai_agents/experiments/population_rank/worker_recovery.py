import hashlib,json,sys,time
from pathlib import Path
import numpy as np
import fit_recovery
HERE=Path(__file__).resolve().parent;path=Path(sys.argv[1]);data=json.loads(path.read_text())
assert set(data)=={'raw_prefixes','model_npz','model_json','model_sha256','fit_seed'}
assert len(data['raw_prefixes'])==9 and sum(map(len,data['raw_prefixes']))==679 and all(0<=c<83 for row in data['raw_prefixes'] for c in row)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(data['model_npz'])==data['model_sha256'];meta=json.loads(Path(data['model_json']).read_text());assert meta['mode']=='en_space' and meta['size']==27 and meta['npz_sha256']==data['model_sha256'];model=np.load(data['model_npz'],allow_pickle=False)
def log(stage):
    with (path.parent/'events.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,time=time.monotonic()))+'\n')
log('FIT_ENTER')
try:result=fit_recovery.fit(data['raw_prefixes'],model['quad_scores'],model['unigrams'],data['fit_seed'],path.parent,log)
except TimeoutError as exc:result=dict(status='UNKNOWN_TIMEOUT',reason=str(exc))
log('FIT_EXIT');result.update(input_sha256=sha(path),model_npz_sha256=sha(data['model_npz']),model_json_sha256=sha(data['model_json']),code={name:sha(HERE/name) for name in ['RECOVERY_PROTOCOL.md','population.cu','engine.py','cuda_environment.py','fit_recovery.py','worker_recovery.py']})
print(json.dumps(result,separators=(',',':')),flush=True)
