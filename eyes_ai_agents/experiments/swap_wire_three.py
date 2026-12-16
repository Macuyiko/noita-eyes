from swap_wire_class import solve,edges,data
from swap_wire_verify import replay
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import json
p=Path(__file__)
probes=p.with_name('swap_wire_probes.json')
prior=json.loads(probes.read_bytes())['results']
sites=[18,73,88]
def job(arg):
    d,subset=arg
    extra=[tuple(map(tuple,prior[0]['optional'][j])) for j in subset]
    res=solve(d,edges(True)+extra,data,90000)
    print(d,subset,res['status'],res['stats']['conflicts'],flush=True)
    if res['status']=='True':
        reads=replay(d,res)
        assert all(reads[a]==reads[b] for a,b in extra)
    return dict(d=d,subset=subset,res=res)
if __name__=='__main__':
    jobs=[(r['d'],sub) for n in (3,2) for sub in combinations(sites,n) for r in prior if all(type(r['status'][j])==int for j in sub)]
    with ProcessPoolExecutor(6) as ex:out=list(ex.map(job,jobs))
    files=[p,probes]+[p.with_name(s) for s in ['swap_wire_class.py','swap_wire_verify.py','swap_wire_verify.json']]
    p.with_suffix('.json').write_text(json.dumps(dict(results=out,sites=[prior[0]['optional'][j] for j in sites],coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
