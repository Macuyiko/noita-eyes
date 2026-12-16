import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
from naugam_full_domains import propagate

def test(args):
    d0,stride,rows=args
    s0=41-d0
    scale=pow(stride,-1,83)
    d,s=d0*scale%83,s0*scale%83
    failed=[]
    for p,w in rows.items():
        v,_=propagate({p:w},27,d,s,shared=False,limit=10)
        if v is None:failed.append(p)
    return dict(d=d0,s=s0,stride=stride,failed=failed)
if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_full_domains.py',Path(__file__)]
    rows={p:w[1:] for p,w in json.loads(files[0].read_bytes())['full'].items()}
    with ProcessPoolExecutor(max_workers=12) as pool:
        out=list(pool.map(test,[(d,u,rows) for d in (33,30) for u in range(1,42)]))
    for d in (33,30):
        print(d, [r['stride'] for r in out if r['d']==d and not r['failed']])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Each full panel body raw[1:end) independently, private and arbitrary entry, arbitrary heads in length27 arithmetic progression. Stride normalized by scaling coordinates. Failures apply to any preceding header behavior; survivors pass necessary test only.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
