"""Physically read both affine repeats, using the entry chart to replay copies."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from stutter_class_histories import ROWS,solve,CORPUS,SMALL

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_class_histories.json'


def job(args):
    case,late=args
    a,D,signs=case
    # E1 after raw37 and E2 after raw34 are determined by W1.
    windows=SMALL|{'W1':(25,57),'E4':(21,32)}
    rows=ROWS|{'lateE4':ROWS['E4']}
    if late:windows['lateE4']=(68,102)
    res=solve(rows,a,D,signs,windows,True,50000,
              ('lateE4',[0,8,16,24,28,32,34]) if late else None)
    if 'slots' not in res:return res
    slots=res['slots'];classes=res['heads'];delta=res['delta']
    def decode(p,l,r,k):
        result=[]
        for t in range(l,r):
            h=(pow(a,t-1,83)*slots[ROWS[p][t]]+k)%83
            result.append(h)
            k=(a*k+delta*classes[h])%83
        return result,k
    for p,q,l,r,s in [('W1','E2',29,57,34),('E1','W1',37,50,37),('E4','E5',29,32,29)]:
        # E1 ends at raw37 in the CNF, so replay the longer W1 path there.
        t0=windows[p][0];u0=windows[q][0]
        _,k=decode(p,t0,l,res['origins'][p])
        _,v=decode(q,u0,s,res['origins'][q])
        x,_=decode(p,l,r,k);y,_=decode(q,s,s+r-l,v)
        assert x==y
    if late:
        k=res['origins']['lateE4']
        n=len(res['events']['lateE4'])
        left,_=decode('E4',68,68+n,k)
        right,_=decode('W4',71,71+n,k)
        assert left==right
    return res


if __name__=='__main__':
    old=json.loads(PRIOR.read_bytes())
    cases=[c for c,r in zip(old['cases'],old['results']) if r['status']!='NO']
    data={}
    for late in (False,True):
        if late:cases=[c for c,r in zip(cases,results) if r['status']!='NO']
        with ProcessPoolExecutor(max_workers=5) as pool:
            results=list(pool.map(job,[(c,late) for c in cases]))
        data[str(late)]=dict(cases=cases,results=results)
        print(late,[r['status'] for r in results],flush=True)
    data.update(cap=50000,scope='Raw1 time index; independent free phases at cluster 1 raw25, cluster 2 raw21 and late E4 raw68; both aligned partner windows replayed on SAT.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [CORPUS,PRIOR,Path(__file__),HERE/'stutter_class_histories.py']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(data))
