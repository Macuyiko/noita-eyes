"""Independent coordinate change: make the read set contiguous and scale both moves."""
import json, random
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from naugam_full_domains import propagate,transition_oracle

def check(args):
    stride,start,rows=args
    scale=pow(stride,-1,83)
    d,s=33*scale%83,8*scale%83
    v,why=propagate({i:w[start:start+45] for i,w in enumerate(rows)},27,d,s,limit=9)
    return dict(stride=stride,start=start,excluded=v is None,detail=why)

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_full_domains.py',Path(__file__)]
    panels=list(json.loads(files[0].read_bytes())['full'].values())
    transition_oracle(random.Random(20232))
    with ProcessPoolExecutor(max_workers=8) as pool:
        out=list(pool.map(check,[(u,b,panels) for u in range(1,42) for b in (0,1)]))
    print(sum(r['excluded'] for r in out),len(out),flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='raw[start:start+45) all nine panels, transformed slots by inverse stride; N1423 common-root-only propagation, nine iterations and independent physical local oracle.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

if __name__=='__main__':main()
