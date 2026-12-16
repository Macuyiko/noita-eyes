"""Extend the twelve pre-exposed three-edit configurations to all nine openings."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from stutter_class_histories import ROWS,solve,CORPUS,SMALL

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_class_histories.json'
WINDOWS={p:(1,{'E1':50,'W1':57,'E2':62,'E4':32,'E5':32}.get(p,12)) for p in ROWS}


def job(case):
    a,D,signs=case
    return solve(ROWS,a,D,signs,WINDOWS,True,40000)


if __name__=='__main__':
    old=json.loads(PRIOR.read_bytes())
    cases=[c for c,r in zip(old['cases'],old['results']) if r['status']!='NO']
    with ProcessPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(job,cases))
    print([(c,r['status'],r.get('conflicts')) for c,r in zip(cases,results)],flush=True)
    data=dict(cases=cases,results=results,windows=WINDOWS,cap=40000,
              scope='All raw1 opening decks equal. Whole H5 W1/E2 reached, H3 represented by its affine chart only.',
              hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [CORPUS,Path(__file__),PRIOR,HERE/'stutter_class_histories.py']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(data))
