"""Derive only named local numerical helpers and orchestration, with receipts."""
import ast
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/factoradic_language'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=(OLD/'numerical.py').read_text(encoding='utf-8');tree=ast.parse(source);wanted=['digest','layout','monogram','score']
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted];assert [n.name for n in nodes]==wanted
text='import hashlib\nimport json\nimport numpy as np\n\n'+'\n\n'.join(ast.get_source_segment(source,n) for n in nodes)+'\n'
with (HERE/'common.py').open('x',encoding='utf-8') as f:f.write(text)
runner=(OLD/'run.py').read_text(encoding='utf-8');old="['PROTOCOL.md','extract.py','extraction.json','primitives.py','numerical.py','worker.py','prepare.py','preflight.py','run.py']";new="['PROTOCOL.md','bootstrap.py','derivation.json','common.py','core.py','structure.py','numerical.py','worker.py','prepare.py','preflight.py','run.py']"
assert runner.count(old)==1 and runner.count("proposals_each=250000")==1
runner=runner.replace(old,new).replace('proposals_each=250000','proposals_each=500000').replace("experiment='N99'","experiment='N102'").replace("'N99terminal'","'N102terminal'")
with (HERE/'run.py').open('x',encoding='utf-8') as f:f.write(runner)
with (HERE/'derivation.json').open('x',encoding='utf-8') as f:json.dump(dict(source_hashes={n:sha(OLD/n) for n in ['numerical.py','run.py']},common_functions=wanted,runner_replacements=[old,new,'250000->500000 in reported budget','N99->N102 in experiment/terminal label'],outputs={n:sha(HERE/n) for n in ['common.py','run.py']},bootstrap_sha256=sha(__file__)),f,indent=2)
print('Named helpers and runner derived; receipt written.')
