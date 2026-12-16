import hashlib
import json
from pathlib import Path
import platform
import sys
import time
import numba
import numpy as np
import numerical
path=Path(sys.argv[1]);data=json.loads(path.read_text());assert set(data)=={'prefixes','model_npz','model_json','seed','mode'}
assert sum(map(len,data['prefixes']))==679 and all(0<=v<60 for row in data['prefixes'] for v in row)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
meta=json.loads(Path(data['model_json']).read_text());assert meta['mode']==data['mode'] and sha(data['model_npz'])==meta['npz_sha256']
model=np.load(data['model_npz'],allow_pickle=False);p=model['unigrams'];quad=model['quad_scores']
def log(stage):
    with (path.parent/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(stage=stage,time=time.monotonic()))+'\n')
log('FIT_ENTER');result=numerical.fit(data['prefixes'],quad,p,data['seed'],log);log('FIT_EXIT')
result.update(input_sha256=sha(path),model_npz_sha256=sha(data['model_npz']),model_json_sha256=sha(data['model_json']),runtime=dict(python=platform.python_version(),numpy=np.__version__,numba=numba.__version__),code_sha256={f:sha(Path(__file__).parent/f) for f in ['common.py','core.py','structure.py','numerical.py','worker.py']})
print(json.dumps(result,separators=(',',':')),flush=True)
