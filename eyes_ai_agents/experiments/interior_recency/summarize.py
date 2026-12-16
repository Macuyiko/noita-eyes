"""Read-only N79 summary of original artifacts."""
import hashlib
import json
from pathlib import Path

out=Path(__file__).resolve().parent/'results'
seconds=0;launched=0
for i in range(8):
    p=out/f'plant_{i}'/'result.json'
    if not p.exists():print(i,'NOT YET RECORDED');continue
    r=json.loads(p.read_text())
    print(i,r['diagnosis'],'coverage',r['prefix_coverage'])
    if r['process_launched']:
        launched+=1;seconds+=r['process_elapsed']
        f=r['fit']
        if f:print(' model',f['model_counts'],'proto bytes',f['model_proto_text_bytes'],
                   'native wall',f['wall_seconds'],'deterministic',f['deterministic_time'],
                   'branches',f['branches'],'conflicts',f['conflicts'])
print('workers',launched,'process seconds',seconds)
for name in ['preflight.json','index.json','audit.json']:
    p=out/name
    if p.exists():print(name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
