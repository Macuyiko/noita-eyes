from hashlib import sha256
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = 2147483647
A = 16807
SCALE = 4.656612875e-10 * 83


def bin_of(states):
    return (states*SCALE).astype(np.int64)


def first_at_least(label):
    lo,hi = 1,M
    while lo<hi:
        mid = (lo+hi)//2
        if int(mid*SCALE)<label:
            lo = mid+1
        else:
            hi = mid
    return lo


def generate(seed,n):
    out = [int(seed*SCALE)]
    while len(out)<n:
        seed = seed*A%M
        x = int(seed*SCALE)
        if x!=out[-1]:
            out.append(x)
    return out


def fit(row):
    lower,upper = map(first_at_least,(row[0],row[0]+1))
    counts = [upper-lower]+[0]*(len(row)-1)
    witnesses = []
    for at in range(lower,upper,500000):
        roots = np.arange(at,min(at+500000,upper),dtype=np.int64)
        states = roots
        assert np.all(bin_of(states)==row[0])
        for i,(prev,want) in enumerate(zip(row,row[1:]),1):
            states = states*A%M
            repeat = bin_of(states)==prev
            while np.any(repeat):
                states[repeat] = states[repeat]*A%M
                repeat = bin_of(states)==prev
            match = bin_of(states)==want
            states,roots = states[match],roots[match]
            counts[i] += len(states)
            if not len(states):
                break
        witnesses.extend(int(x) for x in roots)
    assert all(generate(x,len(row))==row for x in witnesses)
    return dict(counts=counts,witnesses=witnesses,
                first_failure=next((i for i,c in enumerate(counts) if not c),None))


def main():
    source = ROOT/"data/corpus.json"
    panels = json.loads(source.read_bytes())["full"]
    assert sum(map(len,panels.values()))==1036
    controls = []
    for seed,n in ((518527,99),(840232418,137)):
        result = fit(generate(seed,n))
        assert seed in result["witnesses"]
        controls.append(dict(seed=seed,length=n,result=result))
    actual = {}
    for start in (0,1):
        actual[start] = {}
        for name,row in panels.items():
            result = fit(row[start:])
            actual[start][name] = result
            print(start,name,result["first_failure"],result["counts"][:8],flush=True)
    paths = (source,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=actual,controls=controls,hashes=hashes))+"\n")


if __name__ == "__main__":
    main()
