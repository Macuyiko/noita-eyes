import hashlib
import json
from pathlib import Path
import numpy as np
from crib_seed_unknown_classes import rows_for
from guarded_decoder_cuts import search

here=Path(__file__).resolve().parent
corpus=here.parent/'data/corpus.json';rows=list(json.loads(corpus.read_bytes())['full'].values())
assert sum(map(len,rows))==1036
prior=here/'guarded_decoder_cuts.json';layouts=here/'guarded_card_hall.json'
heads=json.loads(layouts.read_bytes())['results'];results={}
for seed,rr in json.loads(prior.read_bytes())['results'].items():
    first=np.array(rr[-1]['witness']['slots'])
    base=np.array(rows_for(int(seed))[0]);d=np.arange(83);d[:16]=(np.arange(16)+1)%16
    moves=np.array([base,d[base]]);tags=np.array(heads[seed]['fit']['tags'])
    print(seed,flush=True)
    results[seed]=search(rows,moves,tags,first,(32,),60)
files=[Path(__file__),prior,layouts,corpus,here/'guarded_decoder_cuts.py',here/'guarded_pair_paths.py',here/'crib_seed_unknown_classes.py']
here.joinpath('guarded_decoder_branch32.json').write_text(json.dumps(dict(results=results,coordinates='raw0:32 physical target, fixed raw0:12 schedules, all1036 cells preexposed',
    hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
