import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np
import numba
import numerical
HERE=Path(__file__).resolve().parent;path=Path(sys.argv[1]);data=json.loads(path.read_text());assert set(data)=={'raw_prefixes','positions_npy','positions_sha256','model_npz','model_json','mode','seed'} and len(data['raw_prefixes'])==9 and sum(map(len,data['raw_prefixes']))==679
assert all(0<=v<83 for row in data['raw_prefixes'] for v in row)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(data['positions_npy'])==data['positions_sha256'];pos=np.load(data['positions_npy'],allow_pickle=False);meta=json.loads(Path(data['model_json']).read_text());assert meta['mode']==data['mode'] and sha(data['model_npz'])==meta['npz_sha256'];model=np.load(data['model_npz'],allow_pickle=False)
def log(stage):
    with (path.parent/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(stage=stage,time=time.monotonic()))+'\n')
log('FIT_ENTER');fit=numerical.fit(data['raw_prefixes'],pos,model['quad_scores'],model['unigrams'],data['seed'],path.parent,log);log('FIT_EXIT');fit.update(input_sha256=sha(path),model_npz_sha256=sha(data['model_npz']),model_json_sha256=sha(data['model_json']),positions_sha256=sha(data['positions_npy']),runtime=dict(numpy=np.__version__,numba=numba.__version__),code={f:sha(HERE/f) for f in ['codec.py','primitives.py','common.py','numerical.py','worker.py']})
print(json.dumps(fit,separators=(',',':')),flush=True)
