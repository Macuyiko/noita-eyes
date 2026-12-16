"""Vary every entry rotation for the six late class words that fit both local repeats."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from stutter_joint_blocks import job
from stutter_class_histories import ROWS,chart
from affine_stutter_repeats import pack

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_joint_blocks.json'


def screened(item):
    case,_,(x,word)=item
    a,D,signs=case
    j=2 if a==19 else 1
    delta=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    req={}
    for t,b in enumerate(word,68):
        req.setdefault(ROWS['E4'][t],[]).append((pow(a,t-1,83),x,b))
        x=(a*x+b*delta)%83
    ms,tr=chart(ROWS,*case)
    if not pack(ms,tr,1,0,req,[a,0,a,delta],True):return dict(status='NO',stage='late')
    return job(item)|{'stage':'joint'}


if __name__=='__main__':
    old=json.loads(PRIOR.read_bytes())['1']
    jobs=[]
    for case,r in zip(old['cases'],old['results']):
        if r['status']=='YES':
            word=[r['heads'][str(h)] for h in r['inputs']['late']]
            for k in range(83):jobs.append((case,2,(k,word)))
    with ProcessPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(screened,jobs,chunksize=2))
    records=[dict(case=c,start=k,**r) for (c,_,(k,w)),r in zip(jobs,results)]
    print({v:sum(r['status']==v for r in results) for v in ('YES','NO','UNKNOWN')},flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,hashes={
        p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (PRIOR,Path(__file__),HERE/'stutter_joint_blocks.py')})))
