"""One isolated prefix-only native solve, no truth/source/corpus input."""
import hashlib
import json
import sys
import time
from pathlib import Path
import ortools
from ortools.sat.python import cp_model,cp_model_helper
import model

payload=Path(sys.argv[1])
events=Path(sys.argv[2])


def journal(stage):
    with events.open('a',encoding='utf-8') as f:
        f.write(json.dumps({'stage':stage,'monotonic':time.monotonic()})+'\n')


journal('WORKER_ENTER')
data=json.loads(payload.read_text())
assert set(data)=={'rows','n','cap','seed','wall','deterministic'}
assert data['n']==83 and data['cap']==26 and data['wall']==60 and data['deterministic']==30
result=model.solve(data['rows'],data['n'],data['cap'],data['seed'],data['wall'],data['deterministic'],journal)
result['input_sha256']=hashlib.sha256(payload.read_bytes()).hexdigest()
result['ortools_version']=ortools.__version__
result['dependencies']={str(p):hashlib.sha256(Path(p).read_bytes()).hexdigest()
                        for p in [sys.executable,ortools.__file__,cp_model.__file__,cp_model_helper.__file__]}
journal('SERIALIZE')
print(json.dumps(result,sort_keys=True),flush=True)
