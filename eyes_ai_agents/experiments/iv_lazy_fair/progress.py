"""Read-only compact status; not a verifier or fitting input."""
import json,sys
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent
for name in sys.argv[1:]:
    counts=Counter();times=Counter();heads=set();last=None
    with (P/(name+'.stdout')).open('rb') as f:
        for line in f:
            if not line.endswith(b'\n'):break
            e=json.loads(line);counts[e['event']]+=1;last={k:v for k,v in e.items() if k in ('event','query','head')}
            if e['event']=='QUERY_ENTER':heads.add(e['head'])
            if e['event']=='HALL_CUT':times.update(w[2] for w in e['witnesses'])
    print(json.dumps(dict(name=name,events=dict(counts),heads=len(heads),witness_time_min=min(times,default=None),witness_time_max=max(times,default=None),witness_times_count=len(times),witnesses=sum(times.values()),witnesses_time_le5=sum(v for t,v in times.items() if t<=5),last=last)))
