import sys,time
from pathlib import Path
import numpy as np
import numerical
from common import *
path=Path(sys.argv[1]);data=read(path)
assert set(data)=={'raw_prefixes','positions_npy','positions_sha256','model_npz','model_json','mode','seed'}
assert len(data['raw_prefixes'])==9 and sum(map(len,data['raw_prefixes']))==679
assert all(0<=v<83 for row in data['raw_prefixes'] for v in row)
assert sha(data['positions_npy'])==data['positions_sha256'];pos=np.load(data['positions_npy'],allow_pickle=False)
meta=read(data['model_json']);assert meta['mode']==data['mode'] and sha(data['model_npz'])==meta['npz_sha256'];model=np.load(data['model_npz'],allow_pickle=False)
def log(stage):
    with (path.parent/'events.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,time=time.monotonic()))+'\n')
log('FIT_ENTER')
try:fit=numerical.fit(data['raw_prefixes'],pos,model['quad_scores'],model['unigrams'],data['seed'],path.parent,log)
except TimeoutError as exc:fit=dict(status='UNKNOWN_TIMEOUT',reason=str(exc))
log('FIT_EXIT');fit.update(input_sha256=sha(path),model_npz_sha256=sha(data['model_npz']),model_json_sha256=sha(data['model_json']),positions_sha256=sha(data['positions_npy']),code={f:sha(HERE/f) for f in ['PROTOCOL.md','numerical.py','gpu.py','profile.cu','cuda_environment.py','worker.py','common.py']})
print(json.dumps(fit,separators=(',',':')),flush=True)
