import json,random
from pathlib import Path
from hashlib import sha256
from naugam_chart_root_branch import filter_tree
from naugam_chart_shared_prefix import plant
from naugam_full_domains import propagate

here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'naugam_chart_unguarded_stride.json',here/'naugam_chart_root_branch.py',here/'naugam_chart_shared_prefix.py',here/'naugam_full_domains.py',Path(__file__)]
panels=json.loads(files[0].read_bytes())['full']
results=[]
for r in json.loads(files[1].read_bytes())['results']:
    if r['status']!='open':continue
    stride,start=r['stride'],r['start']
    slots=sorted(i*stride%83 for i in range(27));heads=sum(1<<p for p in slots)
    rows={p:w[start:] for p,w in panels.items()}
    def excluded(rows):return filter_tree(list(rows.values()),heads,{},18) is None
    original=list(rows.values())
    key=random.Random(20234).sample(range(83),83)
    domains=filter_tree(plant(original,slots,33,8,random.Random(20234)),heads,{},18)
    assert domains and all(domains[c]>>h&1 for h,c in enumerate(key))
    assert excluded(rows)
    for p in list(rows):
        candidate={j:w for j,w in rows.items() if j!=p}
        if candidate and excluded(candidate):rows=candidate
    for p,w in list(rows.items()):
        lo,hi=0,len(w)
        while hi-lo>1:
            mid=(hi+lo)//2
            if excluded({**rows,p:w[:mid]}):hi=mid
            else:lo=mid
        rows[p]=w[:hi]
    assert excluded(rows)
    scale=pow(stride,-1,83)
    v,why=propagate(rows,27,33*scale%83,8*scale%83,limit=20)
    result=dict(stride=stride,start=start,raw_ends={j:start+len(w) for j,w in rows.items()},independent_interval_exclusion=v is None,detail=why)
    print(result)
    results.append(result)
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,coords='All survivors of 45-cell unguarded screen; raw[start:raw_end), arbitrary initial common deck, previously exposed.',plant_key_sha=sha256(bytes(key)).hexdigest(),hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
