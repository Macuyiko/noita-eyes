import hashlib,itertools,json,random
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from pysat.solvers import Solver
from reflection_sync import ROOT,check
def job(args):
    tr,s,rs,d,solver,cap=args
    ties=[(0,1,24-tr),(6,7,20-tr)]
    if solver=='cadical195':
        return s,check(rs,s,ties,d,cap,physical=True)
    with patch('reflection_sync.Solver',lambda name,bootstrap_with:Solver(name=solver,bootstrap_with=bootstrap_with)):
        return s,check(rs,s,ties,d,cap,physical=True)
def brute(rs,s,ties,n):
    for deck in itertools.permutations(range(n)):
        used=set();decoded=[]
        for m,row in enumerate(rs):
            q=m*s%n
            d=deck[q:]+deck[:q];hs=[]
            for c in row:
                h=d.index(c);hs.append(h);used.add(h)
                d=tuple(d[(int(h==0)-i)%n] for i in range(n))
            decoded.append(hs)
        used.discard(0)
        if 1 in used or any((-h)%n in used for h in used):continue
        if all(decoded[a][k]==decoded[b][k] for a,b,k in ties):return True
    return False
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rows=list(json.loads(raw)['full'].values())[:8]
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(open(__file__,'rb').read()).hexdigest()}
    rng=random.Random(1479)
    for i in range(50):
        n=5;rs=[[rng.randrange(n) for t in range(4)] for m in range(2)]
        k=rng.randrange(4);rs[1][k]=rs[0][k];ties=[(0,1,k)];s=rng.randrange(n)
        assert brute(rs,s,ties,n)==check(rs,s,ties,4,10000,n,True)['status']
    out['tiny_oracles']=50
    prior=json.loads((ROOT/'experiments/reflection_sync_physical.json').read_bytes())
    with ProcessPoolExecutor(max_workers=8) as ex:
        for tr,d,solver,limit,key in [(1,32,'glucose4',100000,'crossCheck'),(0,32,'cadical195',30000,'raw0')]:
            active=[int(s) for s,v in prior['physical'][str(tr)].items() if v['status'] is not False]
            out[key]=dict(ex.map(job,[(tr,s,[r[tr:] for r in rows],d,solver,limit) for s in active]))
            print(key,[(s,v['status']) for s,v in out[key].items()],flush=True)
    (ROOT/'experiments/reflection_sync_cross.json').write_text(json.dumps(out))
