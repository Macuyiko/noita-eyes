import hashlib
import json
from pathlib import Path
import platform
import sys
import time
import ortools
import model
HERE=Path(__file__).resolve().parent;path=Path(sys.argv[1]);data=json.loads(path.read_text(encoding='utf-8'))
assert set(data)=={'n','cap','H','label_order','rows','seed','wall'}
assert data['n']==83 and data['cap']==26 and data['wall']==180 and len(data['rows'])==9 and sum(map(len,data['rows']))==946
assert all(0<=c<83 for row in data['rows'] for c in row) and set(data['label_order'])==set(range(83))-{data['H']}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def event(stage):
    with (path.parent/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(stage=stage,time=time.monotonic()))+'\n')
event('SOLVE_ENTER');r=model.solve(data);event('SOLVE_EXIT');r.update(input_sha256=sha(path),code_sha256={f:sha(HERE/f) for f in ['model.py','worker.py']},tokens_sha256=sha(HERE.parent/'bank_tokens/tokens.py'),runtime=dict(python=platform.python_version(),ortools=ortools.__version__))
if r['witness']:r['bank_key_sha256']=hashlib.sha256(json.dumps(r['witness']['bank'],separators=(',',':')).encode()).hexdigest()
print(json.dumps(r,separators=(',',':')),flush=True)
