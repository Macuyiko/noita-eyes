from route_safe import run,P,ProcessPoolExecutor,json,hashlib
from pathlib import Path
if __name__=='__main__':
    q=Path(__file__)
    pilot=json.loads(P.with_suffix('.json').read_bytes())
    with ProcessPoolExecutor(12) as pool:
        out=list(pool.map(run,[(i,d,p) for p in (True,False) for d in range(40,2,-1) if d!=7 for i in [0,1]]))
    pilot['hashes'][q.name]=hashlib.sha256(q.read_bytes()).hexdigest()
    pilot['results'].extend(out)
    assert len({tuple(e['job']) for e in pilot['results']})==164
    for start in range(2):
        for state in ('False','None','True'):
            print(start,state,sorted(e['job'][1] for e in pilot['results'] if e['job'][0]==start and not e['job'][2] and e['status']==state))
    q.with_suffix('.json').write_text(json.dumps(pilot)+'\n')
