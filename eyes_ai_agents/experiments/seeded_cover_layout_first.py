import ast,json,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from seeded_cover_active_trace import gates,call,rng,shuffled,SRC,PILOT,COVERS,HERE

if __name__=='__main__':
    exe=Path(sys.argv[1]).resolve();checks=gates(exe)
    assert checks['full']['status']=='fit'
    p=json.loads(SRC.read_bytes())['full']
    cases=[k for k,r in json.loads(PILOT.read_bytes())['results'].items() if r['status']=='yes']
    def job(key):
        seed,mode,skip=ast.literal_eval(key);s=rng(seed)
        rows=[shuffled(83,s) for _ in range(3)]
        root=list(range(83)) if mode=='identity' else shuffled(83,s)
        outcome=call(exe,[r[skip:] for r in p.values()],root,rows,60,2,1000000000)
        print(key,outcome['status'],outcome['nodes'],flush=True)
        return key,outcome
    with ThreadPoolExecutor(16) as pool:
        out=dict(pool.map(job,cases))
    report=dict(results=out,gates=checks,control_rng=2041,scope='Full raw0/raw1 nine-panel traces for all 34 six-cell survivors of N2040. Up to 1e9 layout nodes each. Whole corpus exposed. No plaintext alignment assumed.',
                hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (SRC,PILOT,COVERS,HERE/'pair_seed_calendar.py',HERE/'seeded_cover_active_trace.py',HERE/'seeded_cover_active_trace.c',Path(__file__),Path(__file__).with_suffix('.c'),exe)})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
    print(Counter(r['status'] for r in out.values()))
