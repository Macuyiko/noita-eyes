"""Read-only N77 artifact summary; no fitting or result rewrites."""
import gzip
import hashlib
import json
from pathlib import Path

folder=Path(__file__).resolve().parent/'results'
detail=json.loads(gzip.decompress((folder/'details.json.gz').read_bytes()))
for scope,r in detail['target'].items():
    cert=r['certificate']
    print(scope, r['status'], 'pairs',len(r['collision_pairs']))
    print('nontrivial components',[(len(c['vertices']),c['subgroup_order'],c['coset_action_size'],len(c['collision_pairs'])) for c in r['components'] if len(c['vertices'])>1])
    print('certificate pair',cert['pair'],'loop factors',len(cert['product']),
          'source loop generators',len(cert['loops']),
          'expanded signed generator length',sum(len(cert['loops'][abs(t)-1]['word']) for t in cert['product']))
    print('certificate SHA256',hashlib.sha256(json.dumps(cert,sort_keys=True,separators=(',',':')).encode()).hexdigest())
for name in ['index.json','details.json.gz','audit.json']:
    p=folder/name
    print(name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
