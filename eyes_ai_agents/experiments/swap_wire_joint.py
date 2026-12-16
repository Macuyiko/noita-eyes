from swap_wire_class import solve,edges,data,windows
from swap_wire_verify import replay
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import json
p=Path(__file__)
prior=p.with_name('swap_wire_verify.json')
ds=json.loads(prior.read_bytes())['survivors']
def job(args):
    d,name=args
    fixed=edges(True)
    necessary=set(fixed)
    for k in name:
        a,i,b,j,n=windows[k]
        seq=[((a,i+t),(b,j+t)) for t in range(int(k=='W1S'),n)]
        cuts=[t for t,x in enumerate(seq) if x in fixed]
        necessary.update(seq[min(cuts):max(cuts)+1])
    ties=sorted(necessary)
    res=solve(d,ties,data,45000)
    if res['status']=='True':
        reads=replay(d,res)
        assert all(reads[a]==reads[b] for a,b in ties)
    return dict(d=d,name=name,total=len(ties),res=res)
if __name__=='__main__':
    with ProcessPoolExecutor(7) as ex:
        out=[]
        for name in [list(windows),['H1','H5','W1S','H6'],['H1','H5','W1S']]:
            out.extend(ex.map(job,[(d,name) for d in ds]))
            print(name,out[-1]['total'],Counter(r['res']['status'] for r in out if r['name']==name),flush=True)
    files=[p,prior]+[p.with_name(s) for s in ['swap_wire_class.py','swap_wire_verify.py']]
    p.with_suffix('.json').write_text(json.dumps(dict(results=out,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
