from swap_wire_class import solve,data
from swap_wire_core_proof import core
from swap_wire_verify import replay
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
p=Path(__file__)
prior=p.with_name('swap_wire_audit.json')
base=[tuple(map(tuple,pair)) for pair in json.loads(prior.read_bytes())['base']]
def probe(d):
    t=[78,89] if d==2 else [74,85]
    e=base+[(('E4',i),('W4',i+3)) for i in t]
    z=solve(d,e,data,180000)
    if z['status']=='True':
        h=replay(d,z)
        assert all(h[a]==h[b] for a,b in e)
    print(d,t,z['status'],z['stats']['conflicts'],flush=True)
    return dict(d=d,sites=t,result=z)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:out=list(ex.map(probe,[2,4,8]))
    p.with_suffix('.json').write_text(json.dumps(dict(results=out,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,prior,p.with_name('swap_wire_class.py')]}),indent=1))
