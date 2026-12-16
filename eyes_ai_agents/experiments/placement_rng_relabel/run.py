from hashlib import sha256
import json
from pathlib import Path

from numba import njit,prange,set_num_threads
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = 2147483647
A = 16807
INV = pow(A,-1,M)
SCALE = 83*4.656612875e-10


def signature(row):
    seen = {}
    return [seen.setdefault(x,i) for i,x in enumerate(row)]


def anchor(row):
    return min(((j-i,i,j) for i,x in enumerate(row) for j in range(i+1,len(row))
               if row[j]==x), default=(len(row),0,0))


@njit
def advance(state,prev,step):
    state = state*step%M
    while int(state*SCALE)==prev:
        state = state*step%M
    return state


@njit
def compatible(first, start, pattern):
    # The anchor is the first occurrence of its label in the window.
    state = first
    for _ in range(start):
        # Rewind from the first state in its bin-run to the first state
        # in the previous bin-run, which is the prior emitted state.
        previous = state*INV%M
        if int(previous*SCALE)==int(state*SCALE):
            return False
        state = previous
        symbol = int(state*SCALE)
        previous = state*INV%M
        while int(previous*SCALE)==symbol:
            state = previous
            previous = state*INV%M
    bins = np.empty(len(pattern),dtype=np.int64)
    value = int(state*SCALE)
    for i in range(len(pattern)):
        if i:
            state = advance(state,value,A)
            value = int(state*SCALE)
        for j in range(i):
            if (bins[j]==value)!=(pattern[j]==pattern[i]):
                return False
        bins[i] = value
    return True


@njit(parallel=True)
def scan(lower,upper,pattern,i,j):
    block = 1000000
    parts = (upper-lower+block-1)//block
    survivors = np.zeros(parts,dtype=np.int64)
    examined = np.zeros(parts,dtype=np.int64)
    for part in prange(parts):
        lo = lower+part*block
        for seed in range(lo,min(lo+block,upper)):
            x = int(seed*SCALE)
            state = seed
            prev = x
            for _ in range(j-i):
                state = advance(state,prev,A)
                prev = int(state*SCALE)
            if prev==x:
                examined[part] += 1
                survivors[part] += compatible(seed,i,pattern)
    return examined,survivors


def plain_stream(seed,n):
    out = [int(seed*SCALE)]
    states = [seed]
    while len(out)<n:
        seed = seed*A%M
        x = int(seed*SCALE)
        if x!=out[-1]:
            out.append(x)
            states.append(seed)
    return out,states


def main():
    set_num_threads(6)
    source = ROOT/"data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    planted, states = plain_stream(530524,24)
    renamed = [(33*x+17)%83 for x in planted]
    _,i,j = anchor(renamed)
    counts, matches = scan(states[i],states[i]+1,np.array(signature(renamed)),i,j)
    assert counts.tolist()==matches.tolist()==[1]
    lo,hi = 1,20000
    toy = [0,1,0]
    counts,matches = scan(lo,hi,np.array(toy),0,2)
    want = sum(signature(plain_stream(s,3)[0])==toy for s in range(lo,hi))
    assert int(matches.sum())==want==int(counts.sum())
    row = rows["E1"]
    at = min(range(1,len(row)-23),key=lambda k:(len(set(row[k:k+24])),anchor(row[k:k+24])[0],k))
    window = row[at:at+24]
    _,i,j = anchor(window)
    print("window",at,at+24,"anchor",i,j,flush=True)
    counts,matches = scan(1,M,np.array(signature(window)),i,j)
    paths = (source,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    result = dict(panel="E1",window=[at,at+24],anchor=[i,j],pattern=signature(window),
                  state_range=[1,M],anchor_candidates=counts.tolist(),
                  survivors=matches.tolist(),hashes=hashes)
    (HERE/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    print("anchor candidates",int(counts.sum()),"survivors",int(matches.sum()),flush=True)


if __name__=="__main__":
    main()
