from swap_budget import solve,edges,plant,src,data
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json,time
P=Path(__file__)
scores=P.with_name('swap_wire_verify.json')
def run(d):
    fixed=edges(True);cap=145000
    deck,steps,test=plant(d,fixed)
    assert solve(d,fixed,test,1500,(deck,steps),37)['status']=='True'
    t=time.monotonic()
    res=solve(d,fixed,data,cap,None,37)
    print(d,res['status'],res['stats']['conflicts'],time.monotonic()-t,flush=True)
    return dict(d=d,result=res,seed=2097+d,plant_sha256=sha256(json.dumps([deck,steps,test]).encode()).hexdigest())
if __name__=='__main__':
    with ProcessPoolExecutor(7) as ex:out=list(ex.map(run,json.loads(scores.read_bytes())['survivors']))
    P.with_suffix('.json').write_text(json.dumps(dict(results=out,cap=145000,budget=37,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,P,P.with_name('swap_budget.py'),scores]}),indent=1))
