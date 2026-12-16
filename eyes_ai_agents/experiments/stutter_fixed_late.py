"""Reopen all early choices while keeping only the late history and its phase."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from stutter_joint_blocks import job

HERE=Path(__file__).parent
JOINT=HERE/'stutter_joint_blocks.json'
MAP=HERE/'stutter_slot_support.json'


if __name__=='__main__':
    jobs=[]
    for r in json.loads(MAP.read_bytes())['results']:
        if r['kind']=='maps':
            jobs.append((r['case'],'maps',r['latePhase'],[r['heads'][str(h)] for h in r['lateWord']]))
    d=json.loads(JOINT.read_bytes())
    for k in ('0','1'):
        for case,r in zip(d[k]['cases'],d[k]['results']):
            if r['status']=='YES':
                jobs.append((case,k,r['origins']['late'],[r['heads'][str(h)] for h in r['inputs']['late']]))
    with ProcessPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(job,[(case,2,(start,bits)) for case,_,start,bits in jobs]))
    out=[dict(case=c,source=s,**r) for (c,s,_,_),r in zip(jobs,results)]
    print([(r['source'],r['status']) for r in out],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,hashes={
        p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (MAP,JOINT,Path(__file__),HERE/'stutter_joint_blocks.py')})))
