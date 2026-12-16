"""Extract only three local audited numerical kernels, not the old workflow."""
import ast
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];old=ROOT/'experiments/homophonic_language/run.py';text=old.read_text();tree=ast.parse(text)
parts=['"""N99local60class kernel; extracted numerical primitives only."""\nimport math\nimport numpy as np\nfrom numba import njit\n']
for name in ['gram_score','trial_delta','anneal']:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name);source=ast.get_source_segment(text,node)
    if name=='anneal':assert source.count('83')==4;source=source.replace('83','60')
    else:assert '83' not in source
    parts.append('@njit(cache=True)\n'+source+'\n')
with (HERE/'primitives.py').open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(parts))
binding=dict(old_kernel_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),extracted_sha256=hashlib.sha256((HERE/'primitives.py').read_bytes()).hexdigest(),
    functions=['gram_score','trial_delta','anneal'],changes='Onlyfourclass-size83literals->60andJITcacheenabled;nooldfit/sourcegenerationworkflowimported.')
with (HERE/'extraction.json').open('x',encoding='utf-8') as f:json.dump(binding,f,indent=2)
print('N99three numerical primitives extracted, classsize60.')
