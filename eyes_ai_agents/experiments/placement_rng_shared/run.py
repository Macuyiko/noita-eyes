from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
from random import Random

from numba import njit,prange,set_num_threads
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT/"experiments/placement_rng_distinct/run.py"
spec = spec_from_file_location("distinct_model",PRIOR)
model = module_from_spec(spec)
spec.loader.exec_module(model)
step = model.step
CAP = 80


def trie(rows):
    # Parent node IDs precede children. Existing prefixes reuse their state.
    initial = rows[0][0]
    parent,eyes = [-1],[initial]
    children = {}
    for row in rows:
        assert row[0] == initial
        node = 0
        for eye in row[1:]:
            edge = node,eye
            if edge not in children:
                children[edge] = len(eyes)
                parent.append(node)
                eyes.append(eye)
            node = children[edge]
    return np.array(parent),np.array(eyes)


@njit(parallel=True)
def scan(lo,hi,parent,eyes):
    parts = 512
    tallies = np.zeros((parts,len(eyes)),dtype=np.int64)
    winners = np.zeros((parts,CAP+1),dtype=np.int64)
    maxima = np.zeros((parts,CAP+1),dtype=np.int64)
    for part in prange(parts):
        a = lo+(hi-lo)*part//parts
        b = lo+(hi-lo)*(part+1)//parts
        states = np.empty(len(eyes),dtype=np.int64)
        for seed in range(a,b):
            states[0] = seed
            tallies[part,0] += 1
            maximum = 0
            for i in range(1,len(eyes)):
                p = parent[i]
                states[i],rank = step(states[p],eyes[p],eyes[i],CAP)
                if not rank:
                    break
                maximum = max(maximum,rank)
                tallies[part,i] += 1
            else:
                maxima[part,maximum] += 1
                if winners[part,maximum]==0:
                    winners[part,maximum] = seed
    return tallies.sum(axis=0),maxima.sum(axis=0),winners


def literal(seed,rows):
    maximum = 0
    for row in rows:
        state = seed
        for prev,target in zip(row,row[1:]):
            seen = {prev}
            while target not in seen:
                state = state*16807%2147483647
                seen.add(int(state*model.SCALE))
            maximum = max(maximum,len(seen)-1)
            if maximum>CAP:
                return None
    return maximum


def main():
    set_num_threads(6)
    rng = Random(534)
    seed = 1707854551
    common = [rng.randint(1,37) for _ in range(20)]
    plant = [model.encode(seed,common+[rng.randint(1,37) for _ in range(n)])
             for n in (78,82,97,81,116,103,98,99,93)]
    p,x = trie(plant)
    assert len(x)<sum(map(len,plant))
    counts,hist,_ = scan(seed-32,seed+33,p,x)
    assert sum(hist)==sum(literal(s,plant) is not None for s in range(seed-32,seed+33))
    assert counts[-1]>0 and literal(seed,plant)<=37
    source = ROOT/"data/corpus.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    views = [row[1:] for row in raw.values()]
    p,x = trie(views)
    lo,hi = map(model.first_state,(66,67))
    print("start states",hi-lo,"tree nodes",len(x),flush=True)
    counts,hist,winners = scan(lo,hi,p,x)
    witnesses = {}
    for maximum in np.nonzero(hist)[0]:
        seed = int(next(s for s in winners[:,maximum] if s))
        assert literal(seed,views)==maximum
        witnesses[int(maximum)] = seed
    paths = (source,HERE/"PLAN.md",PRIOR,Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    result = dict(range=[lo,hi],counts=counts.tolist(),maxima=hist.tolist(),
                  witnesses=witnesses,hashes=hashes,parents=p.tolist(),eyes=x.tolist())
    (HERE/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    print("survivors",int(counts[-1]),"minimum",min(witnesses,default=None),flush=True)


if __name__=="__main__":
    main()
