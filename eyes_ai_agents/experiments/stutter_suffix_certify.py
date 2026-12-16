"""Resolve a whole ending across origins via independently conditioned physical words."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import stutter_word_refits as refit
from stutter_word_census import HERE,CORPUS,ROWS,A,DELTA,END
from stutter_card18_joint import run as conditioned, KEY

PRIOR=HERE/'stutter_all_start_census.json'


def check(job):
    s,w=job
    refit.START=s
    name,row=refit.resolve((format(w,'024b'),['actual','displaced']))
    return [s,w,{k:v['status'] for k,v in row.items()},{k:v for k,v in row.items() if v['status']=='YES'}]


if __name__=='__main__':
    words=json.loads(PRIOR.read_bytes())['words']
    counts=Counter(w&255 for ls in words for w in ls)
    suffix=min(counts,key=lambda w:(counts[w],w))
    jobs=[(s,w) for s,ls in enumerate(words) for w in ls if w&255==suffix]
    positive=conditioned((0,25,63,False))
    assert positive['status']=='YES'
    with ProcessPoolExecutor(max_workers=16) as pool:r=list(pool.map(check,jobs,chunksize=4))
    print(suffix,len(set(s for s,w in jobs)),{k:Counter(x[2][k] for x in r) for k in ('actual','displaced')})
    files=[Path(__file__),PRIOR,CORPUS,HERE/'stutter_word_refits.py',HERE/'stutter_card18_joint.py',HERE/'stutter_word_census.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(suffix=suffix,records=r,positive=positive,coords='raw1:26 all nine, same fork; all starts for smallest supported 8-bit ending',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),separators=(',',':')))
