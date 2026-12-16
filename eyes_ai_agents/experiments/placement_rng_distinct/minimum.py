from hashlib import sha256
import json
from pathlib import Path

from numba import njit,prange,set_num_threads
import numpy as np

from run import step,first_state,encode,SCALE


@njit(parallel=True)
def minimum(lo,hi,row):
    by_block = np.zeros((512,75),dtype=np.int64)
    for k in prange(512):
        a = lo+(hi-lo)*k//512
        b = lo+(hi-lo)*(k+1)//512
        for seed in range(a,b):
            state = seed
            maximum = 0
            for i in range(1,len(row)):
                state,rank = step(state,row[i-1],row[i],74)
                if not rank:
                    break
                maximum = max(maximum,rank)
            else:
                if by_block[k,maximum]==0:
                    by_block[k,maximum]=seed
    return by_block


here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
row = json.loads(source.read_bytes())["full"]["E1"]
set_num_threads(6)
plant = encode(12345678,[1,74,37,16,12])
control = minimum(12345678,12345679,np.array(plant))
assert np.nonzero(control)[1].tolist()==[74]
results = {}
for start in (0,1):
    view = row[start:]
    a,b = map(first_state,(view[0],view[0]+1))
    tested = minimum(a,b,np.array(view))
    nonempty = np.nonzero(np.any(tested,axis=0))[0]
    witness = None
    cap = None
    if len(nonempty):
        cap = int(nonempty[0])
        witness = int(next(seed for seed in tested[:,cap] if seed))
        state = witness
        ranks = []
        for previous,target in zip(view,view[1:]):
            state,rank = step(state,previous,target,cap)
            assert rank>0
            ranks.append(rank)
        assert max(ranks)==cap and encode(witness,ranks)==view
    results[start] = dict(minimum=cap,witness=witness,populated_caps=nonempty.tolist(),
                          state_range=[a,b])
    print(start,results[start],flush=True)
paths = (source,here/"run.py",here/"MINIMUM_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"minimum.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
