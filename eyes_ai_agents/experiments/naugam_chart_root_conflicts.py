import json
from pathlib import Path
from naugam_chart_shared_prefix import check
from hashlib import sha256
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'naugam_chart_gap_check.json',here/'naugam_chart_shared_prefix.py',Path(__file__)]
panels=json.loads(files[0].read_bytes())['full']
charts=json.loads(files[1].read_bytes())['results']
res=[]
for d,s,name,start in [(33,8,'alphabetical',1),(33,8,'edges',1),(33,8,'selected',1),(30,11,'edges',0),(30,11,'edges',1)]:
    rows={p:w[start:] for p,w in panels.items()}
    heads=sum(1<<int(i) for i in next(v['heads'] for v in charts if (v['d'],v['s'],v['chart'])==(d,s,name)))
    def survives(rs):return check(list(rs.values()),heads,d,s)
    for p in list(rows):
        trial={j:w for j,w in rows.items() if j!=p}
        if trial and not survives(trial):rows=trial
    for p,w in rows.copy().items():
        lo,hi=0,len(w)
        while hi-lo>1:
            mid=(hi+lo)//2
            if survives({**rows,p:w[:mid]}):lo=mid
            else:hi=mid
        rows[p]=w[:hi]
    assert not survives(rows)
    r=dict(d=d,s=s,chart=name,start=start,raw_ends={j:start+len(w) for j,w in rows.items()})
    print(r,flush=True)
    res.append(r)
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=res,coords='raw[start:raw_end), sufficient panel subsets, previously exposed',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

