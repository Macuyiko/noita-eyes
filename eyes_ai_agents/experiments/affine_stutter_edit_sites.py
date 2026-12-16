"""For a common multiplier, locate every possible unchanged middle input."""
import hashlib
import itertools
import json
from pathlib import Path
from affine_stutter_repeats import pack,projections

here=Path(__file__).parent
src=here/'affine_stutter_repeats.json'
corpus=here.parent/'data/corpus.json'
rows=json.loads(corpus.read_bytes())['full']
prior=json.loads(src.read_bytes())
words=list(itertools.product(range(2),repeat=4))
out={}
for a in prior['commonMultiplier']:
    avoid=set()
    closed=[]
    for u,v in itertools.combinations(words,2):
        x=y=0
        optional=[]
        for i,(p,q) in enumerate(zip(u,v)):
            if p==q and x!=y:optional.append(i)
            x,y=(a*x+p)%83,(a*y+q)%83
        if x==y:
            closed.append([u,v,optional])
            avoid.update(optional)
    record=dict(closed=closed,possiblyUnchanged=sorted(avoid))
    if avoid:
        j,=avoid
        maps=projections(rows)[:2]
        starts=[25,33,21]
        for s,(p,q) in zip(starts,[('E1','W1'),('E1','W1'),('E4','E5')]):
            maps.append({rows[p][s+j]:rows[q][s+j]})
        n=0
        for D in range(1,83):
            for signs in itertools.product((1,-1),repeat=2):
                shifts=[D*sign*pow(a,starts[0]-s,83)%83 for sign,s in zip((1,*signs),starts)]
                tr=[(pow(a,-3,83),0),(pow(a,-5,83),1)]+[(1,d) for d in shifts]
                n+=int(pack(maps,tr,1,0,{},[1,0,1,1],False))
        record['jointChartChoices']=n
    out[a]=record
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,hashes={
    f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [src,corpus,Path(__file__)]})))
print([(a,r['possiblyUnchanged'],r.get('jointChartChoices')) for a,r in out.items()])
