from hashlib import sha256
import json
from pathlib import Path
from random import Random

from numba import njit,prange,set_num_threads
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = 2147483647
A = 16807
SCALE = 83*4.656612875e-10


@njit
def step(state,previous,target,cap):
    low,high = np.uint64(0),np.uint64(0)
    rank = 0
    while rank<cap:
        state = state*A%M
        value = int(state*SCALE)
        if value==previous:
            continue
        mask = np.uint64(1)<<np.uint64(value%64)
        if value<64:
            if low&mask:
                continue
            low |= mask
        else:
            if high&mask:
                continue
            high |= mask
        rank += 1
        if value==target:
            return state,rank
    return state,0


@njit(parallel=True)
def scan(lower,upper,row):
    block = 100000
    parts = (upper-lower+block-1)//block
    counts = np.zeros((parts,2,len(row)),dtype=np.int64)
    witness = np.zeros(parts,dtype=np.int64)
    for part in prange(parts):
        first = lower+part*block
        for seed in range(first,min(first+block,upper)):
            if int(seed*SCALE)!=row[0]:
                continue
            state = seed
            max_rank = 0
            counts[part,0,0] += 1
            counts[part,1,0] += 1
            for i in range(1,len(row)):
                state,rank = step(state,row[i-1],row[i],60)
                if rank==0:
                    break
                max_rank = max(max_rank,rank)
                counts[part,1,i] += 1
                if max_rank<=37:
                    counts[part,0,i] += 1
                if i==len(row)-1:
                    witness[part] = seed
    return counts.sum(axis=0),witness


def encode(seed,inputs):
    state = seed
    row = [int(state*SCALE)]
    for u in inputs:
        seen = {row[-1]}
        while True:
            state = state*A%M
            value = int(state*SCALE)
            seen.add(value)
            if len(seen)==u+1:
                row.append(value)
                break
    return row


def ref(row,lower,upper):
    results = [[0]*len(row) for _ in range(2)]
    for seed in range(lower,upper):
        if int(seed*SCALE)!=row[0]:
            continue
        state = seed
        results[0][0]+=1
        results[1][0]+=1
        ranks = []
        for i,(previous,target) in enumerate(zip(row,row[1:]),1):
            seen = {previous}
            while target not in seen and len(seen)<=60:
                state = state*A%M
                seen.add(int(state*SCALE))
            if target not in seen:
                break
            ranks.append(len(seen)-1)
            results[1][i]+=1
            results[0][i]+=max(ranks)<=37
    return results


def first_state(label):
    lo,hi = 1,M
    while lo<hi:
        mid = (lo+hi)//2
        if int(mid*SCALE)<label:
            lo = mid+1
        else:
            hi = mid
    return lo


def main():
    set_num_threads(6)
    rng = Random(532)
    seed = 12345678
    controls = encode(seed,[rng.randint(1,37) for _ in range(98)])
    exact,witness = scan(seed,seed+1,np.array(controls))
    assert exact.tolist()==[[1]*99,[1]*99] and witness.tolist()==[seed]
    lower,upper = seed-750,seed+750
    assert scan(lower,upper,np.array(controls[:10]))[0].tolist()==ref(controls[:10],lower,upper)
    source = ROOT/"data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    cases = {}
    for start in (0,1):
        row = rows["E1"][start:]
        lo,hi = map(first_state,(row[0],row[0]+1))
        counts,witness = scan(lo,hi,np.array(row))
        counts = counts.tolist()
        failures = [next((i+start for i,n in enumerate(c) if not n),None) for c in counts]
        cases[str(start)] = dict(counts=counts,first_failure_raw=failures,
                                 state_range=[lo,hi],witnesses=[int(w) for w in witness if w])
        print(start,failures,[c[:12] for c in counts],flush=True)
    paths = (source,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(cases=cases,hashes=hashes,
        plant={"first_state":seed,"cells":len(controls)}),indent=2)+"\n")


if __name__=="__main__":
    main()
