import json
from pathlib import Path
from naugam_chart_shared_prefix import check
from hashlib import sha256
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'naugam_chart_shared_prefix.py',Path(__file__)]
rows=list(json.loads(files[0].read_bytes())['full'].values())
out=[]
for d,s in [(33,8),(30,11)]:
    for start in (0,1):
        data=[r[start:] for r in rows]
        lo,hi=0,42
        while hi-lo>1:
            k=(hi+lo)//2
            if check(data,(1<<k)-1,d,s):hi=k
            else:lo=k
        if lo:
            assert not check(data,(1<<lo)-1,d,s)
        out.append(dict(d=d,s=s,start=start,excluded_width=lo,first_uncertified=hi))
        print(out[-1],flush=True)
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='raw[start:end), all nine panels, previously exposed. Monotonicity of actual model gives exclusions for subsets of rejected widths. Surviving widths not witnesses.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
