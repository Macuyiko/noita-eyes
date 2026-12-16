"""Profile every distinct observed cell-25 assignment under two recovered main words."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from pathlib import Path
import hashlib
import json
import stutter_card18_joint as check
from stutter_word_census import A,D,SIGNS,HERE,CORPUS,ROWS,chart
from stutter_card18_joint import NAMES,KEY
PRIOR=HERE/'stutter_six_joint.json'
CTRL=next(r for r in json.loads(PRIOR.read_bytes())['records'] if r['control'] and r['status']=='YES')
KEYS=[KEY,CTRL]
ACTUAL=tuple(ROWS[n][25] for n in NAMES)
DISPLACED=ACTUAL[1:]+ACTUAL[:1]


def run(job):
    idx,assign,*extra=job
    mask=extra[0] if extra else 63
    rows={n:list(v) for n,v in ROWS.items()}
    for n,c in zip(NAMES,assign):rows[n][25]=c
    assert chart(rows,A,D,SIGNS)==chart(ROWS,A,D,SIGNS)
    check.KEY=KEYS[idx]
    check.ROWS=rows
    r=check.run((0,26,mask,False))
    return dict(key=idx,assign=assign,mask=mask,status=r['status'],witness=r if r['status']=='YES' else None)


if __name__=='__main__':
    assignments=sorted(set(permutations(ACTUAL)))
    assert len(assignments)==120
    with ProcessPoolExecutor(max_workers=14) as pool:r=list(pool.map(run,[(i,a) for i in range(2) for a in assignments]))
    for idx in range(2):
        group=[v for v in r if v['key']==idx]
        print(idx,Counter(v['status'] for v in group),[(v['assign'],v['status']) for v in group if v['assign'] in (ACTUAL,DISPLACED)])
        good=[v for v in group if v['status']=='YES']
        if good:print('min changes',min(sum(a!=b for a,b in zip(v['assign'],ACTUAL)) for v in good),[sorted({v['assign'][i] for v in good}) for i in range(6)])
    assert any(v['assign']==DISPLACED and v['key']==1 and v['status']=='YES' for v in r)
    single=[]
    for idx in range(2):
        for i in range(6):
            for c in sorted(set(ACTUAL)):
                values=list(ACTUAL);values[i]=c
                single.append((idx,tuple(values),1<<i))
    with ProcessPoolExecutor(max_workers=14) as pool:
        probes=list(pool.map(run,single+[(1,ACTUAL,m) for m in range(64)]))
    for idx in range(2):
        supports=[{v['assign'][i] for v in probes if v['key']==idx and v['mask']==1<<i and v['status']=='YES'} for i in range(6)]
        print('single-column prediction',idx,sum(all(v in s for v,s in zip(a,supports)) for a in assignments),supports)
    bad={v['mask'] for v in probes if v['key']==1 and v['assign']==ACTUAL and v['status']=='NO'}
    print('minimal actual conflicts',sorted(m for m in bad if not any(k!=m and k&m==k for k in bad)))
    files=[Path(__file__),CORPUS,PRIOR,HERE/'stutter_start_phases.json',HERE/'stutter_card18_joint.py',HERE/'stutter_slot_support.py',HERE/'stutter_class_histories.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=r,probes=probes,panels=NAMES,actual=ACTUAL,displaced=DISPLACED,coords='raw25 replacements only; every raw1:25 panel prefix identical; real N1734 main word and displaced N1740 main word held in turn. Refit full chart, all six side histories and head classes.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

