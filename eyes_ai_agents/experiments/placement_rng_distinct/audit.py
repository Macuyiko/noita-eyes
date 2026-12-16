from hashlib import sha256
import json
from pathlib import Path

from numba import njit,prange,set_num_threads
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
scale = 83*4.656612875e-10
mod = (1<<31)-1


@njit(parallel=True)
def independent(lo,hi,row,cap):
    counts = np.zeros((256,len(row)),dtype=np.int64)
    for part in prange(256):
        seen = np.zeros(83,dtype=np.int64)
        stamp = 0
        begin = lo+(hi-lo)*part//256
        end = lo+(hi-lo)*(part+1)//256
        for first in range(begin,end):
            assert int(first*scale)==row[0]
            counts[part,0]+=1
            s = first
            for i in range(1,len(row)):
                stamp+=1
                seen[row[i-1]]=stamp
                rank = 0
                while rank<cap and seen[row[i]]!=stamp:
                    s = s*16807%mod
                    eye = int(s*scale)
                    if seen[eye]!=stamp:
                        rank+=1
                        seen[eye]=stamp
                if seen[row[i]]!=stamp:
                    break
                counts[part,i]+=1
    return counts.sum(axis=0)


if __name__=="__main__":
    set_num_threads(6)
    saved = json.loads((here/"result.json").read_bytes())
    for file,digest in saved["hashes"].items():
        assert sha256((root/file).read_bytes()).hexdigest()==digest
    row = json.loads((root/"data/corpus.json").read_bytes())["full"]["E1"]
    for start in (0,1):
        result = saved["cases"][str(start)]
        lo,hi = result["state_range"]
        assert int((lo-1)*scale)<row[start]<=int(lo*scale)
        assert int((hi-1)*scale)==row[start]<int(hi*scale)
        for j,cap in enumerate((37,60)):
            actual = independent(lo,hi,np.array(row[start:]),cap)
            assert actual.tolist()==result["counts"][j]
            print("PASS independent marks",start,cap,flush=True)
