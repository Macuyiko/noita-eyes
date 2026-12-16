import json
from pathlib import Path

import numpy as np
from numba import njit,prange,set_num_threads

here = Path(__file__).resolve().parent
root = here.parents[1]
scale = 83*4.656612875e-10


@njit(parallel=True)
def scan(lo,hi,window):
    counts = np.zeros((384,5),dtype=np.int64)
    for block in prange(384):
        start = lo+(hi-lo)*block//384
        end = lo+(hi-lo)*(block+1)//384
        seen = np.zeros(83,dtype=np.int64)
        reference = np.empty(4,dtype=np.int64)
        serial = 0
        for first in range(start,end):
            counts[block,0]+=1
            state = first
            for i in range(1,35):
                serial += 1
                seen[window[i-1]] = serial
                target = window[i]
                track = i<=4 or i>=31
                rank = 0
                while True:
                    state = state*16807%2147483647
                    eye = int(state*scale)
                    if track and seen[eye]!=serial:
                        seen[eye] = serial
                        rank += 1
                    if eye==target:
                        break
                if i<=4:
                    reference[i-1] = rank
                elif i>=31:
                    if reference[i-31]!=rank:
                        break
                    counts[block,i-30]+=1
    return counts.sum(axis=0)


set_num_threads(6)
saved = json.loads((here/"ties.json").read_bytes())
row = json.loads((root/"data/corpus.json").read_bytes())["full"]["W1"]
start,end = saved["window"]
counts = scan(*saved["range"],np.array(row[start:end])).tolist()
assert counts==saved["counts"][:5]
print("PASS: independent full four-tie scan",counts)
