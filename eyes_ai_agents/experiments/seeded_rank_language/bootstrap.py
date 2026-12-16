"""Derive only named local numerical primitives, with exact transformation receipt."""
import ast
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/factoradic_language'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
old=(OLD/'primitives.py').read_text();tree=ast.parse(old);parts=['import math\nimport numpy as np\nfrom numba import njit\n'];names=['gram_score','trial_delta','anneal']
for name in names:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name);text=ast.get_source_segment(old,node)
    if name=='anneal':
        assert text.count('60')==4;text=text.replace('60','82')
        assert text.count('probabilities, steps, seed)')==1;text=text.replace('probabilities, steps, seed)','probabilities, initial_key, steps, seed)')
        assert text.count('key = np.zeros(82, dtype=np.int64)')==1;text=text.replace('key = np.zeros(82, dtype=np.int64)','key = initial_key.copy()')
        line='        key[glyph] = min(np.searchsorted(cumulative, np.random.random()), size - 1)\n';assert text.count(line)==1;text=text.replace(line,'')
    parts.append('@njit(cache=True)\n'+text+'\n')
with (HERE/'primitives.py').open('x',encoding='utf-8') as f:f.write('\n'.join(parts))
source=(OLD/'numerical.py').read_text();tree=ast.parse(source);wanted=['digest','layout','monogram','score'];nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted];assert [n.name for n in nodes]==wanted
common='import hashlib\nimport json\nimport numpy as np\n\n'+'\n\n'.join(ast.get_source_segment(source,n).replace('60','82') for n in nodes)+'\n'
with (HERE/'common.py').open('x',encoding='utf-8') as f:f.write(common)
with (HERE/'derivation.json').open('x',encoding='utf-8') as f:json.dump(dict(source_hashes={name:sha(OLD/name) for name in ['primitives.py','numerical.py']},functions=names+ wanted,changes='60->82 only in fixed class counts; anneal takes initial_key and retains its entries instead of random initialization; unchanged scoring/delta/move/temperature rules.',outputs={name:sha(HERE/name) for name in ['primitives.py','common.py']},bootstrap_sha256=sha(__file__)),f,indent=2)
print('N111 warm82-class primitives and score helpers derived with receipt.')
