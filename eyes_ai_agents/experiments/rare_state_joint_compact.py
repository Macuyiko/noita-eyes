from rare_state_joint_color import here,source,color
import json,hashlib
from pathlib import Path
src=here/'rare_state_joint.json'
bounds=here/'rare_state_joint_diversity.json'
record=json.loads(src.read_bytes())['results']['59']
merge=json.loads(bounds.read_bytes())['coloring']
for seed in range(2000):
    key=color(record,seed,merge)
    if key:break
if key:
    assert len(set(key['decoded']['E2'][39:71]))==14
(here/'rare_state_joint_compact.json').write_text(json.dumps(dict(key=key,seed=seed,
    coords='full raw0, fitted',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in (src,bounds,source,Path(__file__),here/'rare_state_joint_color.py')})))
print(seed,bool(key))
