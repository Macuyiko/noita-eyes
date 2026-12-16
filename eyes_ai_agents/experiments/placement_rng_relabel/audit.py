from hashlib import sha256
import json
from pathlib import Path

from numba import njit,prange,set_num_threads
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
mod = (1<<31)-1
scale = 4.656612875e-10*83


@njit(parallel=True)
def literal(raw):
    counts = np.zeros(2048,dtype=np.int64)
    for block in prange(len(counts)):
        lo = 1+(mod-1)*block//len(counts)
        hi = 1+(mod-1)*(block+1)//len(counts)
        values = np.empty(len(raw),dtype=np.int64)
        for seed in range(lo,hi):
            state = seed
            values[0] = int(state*scale)
            possible = True
            for i in range(1,len(raw)):
                eye = values[i-1]
                while eye==values[i-1]:
                    state = state*16807%mod
                    eye = int(state*scale)
                values[i] = eye
                for j in range(i):
                    if (raw[j]==raw[i]) != (values[j]==eye):
                        possible = False
                        break
                if not possible:
                    break
            counts[block] += possible
    return counts


if __name__ == "__main__":
    set_num_threads(6)
    result = json.loads((here/"result.json").read_bytes())
    for name,digest in result["hashes"].items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest
    rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
    lo,hi = result["window"]
    window = rows[result["panel"]][lo:hi]
    assert len(window)==24 and lo>=1
    count = int(literal(np.array(window)).sum())
    assert count==sum(result["survivors"])
    print("PASS: independent direct state enumeration",count)
