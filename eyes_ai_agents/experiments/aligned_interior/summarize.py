"""Read-only N81 work summary."""
import hashlib
import json
from pathlib import Path

out=Path(__file__).resolve().parent/'results'
total=0
for i in range(4):
    r=json.loads((out/f'aligned_{i}'/'result.json').read_text())
    print(i,r['diagnosis'],'coverage',r['coverage'])
    if r['fit']:
        f=r['fit'];total+=r['process_elapsed']
        print('elapsed',r['process_elapsed'],'native',f['wall_seconds'],'det',f['deterministic_time'],
              'branches',f['branches'],'conflicts',f['conflicts'],'counts',f['model_counts'])
print('sum_worker_seconds',total)
for name in ['index.json','audit.json','preflight.json']:
    p=out/name;print(name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
