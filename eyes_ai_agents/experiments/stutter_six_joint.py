"""Compare the split-at-cell-three encoding on all origins and check an earlier positive."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
from stutter_six_origins import solve,HERE,CORPUS,ROWS,KEY,A,DELTA

if __name__=='__main__':
    k=KEY['start']
    for t in (1,2):k=(A*k+DELTA*KEY['heads'][str((pow(A,t-1,83)*KEY['q'][str(ROWS['W1'][t])]+k)%83)])%83
    jobs=[(k,False,25,None,False,True)]+[(s,c,26,None,False,True) for s in range(83) for c in (False,True)]
    with ProcessPoolExecutor(max_workers=14) as pool:r=list(pool.map(solve,jobs))
    print(r[0]['status'],[Counter(v['status'] for v in r[1:] if v['control']==c) for c in (False,True)])
    files=[Path(__file__),CORPUS,HERE/'stutter_six_origins.py',HERE/'stutter_start_phases.json',HERE/'stutter_slot_support.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=r,coords='raw1:26 all nine, split at raw3, same fork; cyclic tail exchange control',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
