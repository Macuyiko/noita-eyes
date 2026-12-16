from hashlib import sha256
import json
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
m = (1<<31)-1
inv = pow(16807,-1,m)
scale = 83*4.656612875e-10


def previous(states,want):
    # Reverse one emit event by first stepping backward to the previous
    # bin, then taking all earlier contiguous states from the same bin.
    state = states*inv%m
    state = state[(state*scale).astype(np.int64)==want]
    while len(state):
        yield state
        state = state*inv%m
        state = state[(state*scale).astype(np.int64)==want]


def count(prefix):
    want = prefix[-1]
    lo = max(1,int(want/scale)-1)
    hi = min(m,int((want+1)/scale)+2)
    total = 0
    for at in range(lo,hi,500000):
        states = np.arange(at,min(hi,at+500000),dtype=np.int64)
        states = states[(states*scale).astype(np.int64)==want]
        layers = [states]
        for prior in reversed(prefix[:-1]):
            layers = [chunk for layer in layers for chunk in previous(layer,prior)]
            if not layers:
                break
        total += sum(map(len,layers))
    return total


if __name__=="__main__":
    result = json.loads((here/"result.json").read_bytes())
    for file,digest in result["hashes"].items():
        assert sha256((root/file).read_bytes()).hexdigest()==digest
    rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
    for start in (0,1):
        outcome = result["results"][str(start)]["E1"]
        failure = outcome["first_failure"]
        panel = rows["E1"][start:]
        for end in (failure,failure+1):
            actual = count(panel[:end])
            assert actual==outcome["counts"][end-1]
        print("PASS: E1 reverse count in framing",start)
