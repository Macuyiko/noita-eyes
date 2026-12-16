from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
from random import Random

from numba import njit,prange,set_num_threads
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
prior = root/"experiments/placement_rng_distinct/run.py"
spec = spec_from_file_location("prior_distinct",prior)
model = module_from_spec(spec)
spec.loader.exec_module(model)
step = model.step
scale = model.SCALE


@njit(parallel=True)
def search(lo,hi,row):
    counts = np.zeros((512,6),dtype=np.int64)
    witnesses = np.zeros(512,dtype=np.int64)
    for part in prange(512):
        first = lo+(hi-lo)*part//512
        stop = lo+(hi-lo)*(part+1)//512
        ranks = np.empty(5,dtype=np.int64)
        for seed in range(first,stop):
            if int(seed*scale)!=row[0]:
                continue
            counts[part,0]+=1
            state = seed
            for i in range(1,6):
                state,rank = step(state,row[i-1],row[i],82)
                ranks[i-1]=rank
            for i in range(6,31):
                target = row[i]
                while True:
                    state = state*16807%2147483647
                    if int(state*scale)==target:
                        break
            for i in range(31,36):
                state,rank = step(state,row[i-1],row[i],82)
                if rank!=ranks[i-31]:
                    break
                counts[part,i-30]+=1
            else:
                witnesses[part]=seed
    return counts.sum(axis=0),witnesses


def decode(seed,row):
    result = []
    for prev,target in zip(row,row[1:]):
        seen = {prev}
        while target not in seen:
            seed = seed*16807%2147483647
            seen.add(int(seed*scale))
        result.append(len(seen)-1)
    return result


def main():
    set_num_threads(6)
    rng = Random(535)
    seed = 812345678
    prefix = [rng.randint(1,82) for _ in range(30)]
    plant = model.encode(seed,prefix+prefix[:5])
    a,b = seed-100,seed+101
    known,_ = search(a,b,np.array(plant))
    literal = [0]*6
    for state in range(a,b):
        if int(state*scale)!=plant[0]:
            continue
        ranks = decode(state,plant)
        literal[0]+=1
        for i in range(5):
            if ranks[i]!=ranks[30+i]:
                break
            literal[i+1]+=1
    assert known.tolist()==literal and literal[-1]>=1
    source = root/"data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    window = rows["W1"][40:76]
    a,b = map(model.first_state,(window[0],window[0]+1))
    print("tie scan",b-a,flush=True)
    counts,witnesses = search(a,b,np.array(window))
    witnesses = [int(s) for s in witnesses if s]
    for state in witnesses:
        ranks = decode(state,window)
        assert ranks[:5]==ranks[30:35]
    paths = (source,prior,here/"TIES_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
    result = dict(counts=counts.tolist(),witnesses=witnesses,range=[a,b],window=[40,76],
                  ties=[[41+i,71+i] for i in range(5)],hashes=hashes)
    (here/"ties.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result["counts"],flush=True)


if __name__=="__main__":
    main()
