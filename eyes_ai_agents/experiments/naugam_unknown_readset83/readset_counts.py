"""Descriptive key-shape counts; no fitting or changes to the frozen search."""
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def path_polynomial(n):
    previous=[1];current=[1,1]if n else[1]
    if n==0:return current
    for length in range(2,n+1):
        result=current+[0]
        for k,value in enumerate(previous):result[k+1]+=value
        previous,current=current,result
    return current


def cycle_polynomial(n):
    # Split on occupancy of vertex0: if occupied, its two neighbours are absent.
    absent=path_polynomial(n-1);occupied=path_polynomial(n-3)
    result=absent+[0]
    for k,value in enumerate(occupied):result[k+1]+=value
    while result[-1]==0:result.pop()
    return result


def main():
    tiny=0
    for n in range(3,13):
        observed=[0]*(n//2+1)
        for bits in itertools.product([0,1],repeat=n):
            if all(not(bits[i]and bits[(i+1)%n])for i in range(n)):observed[sum(bits)]+=1
            tiny+=1
        assert observed==cycle_polynomial(n)
    n=83;counts=cycle_polynomial(n)
    closed=[1]+[n*math.comb(n-k,k)//(n-k)for k in range(1,n//2+1)]
    assert counts==closed
    anchored=[0]+[math.comb(n-k-1,k-1)for k in range(1,n//2+1)]
    assert all(anchored[k]*n==k*counts[k]for k in range(1,len(counts)))
    maximal37=n*math.comb(37,9)//37
    result=dict(n=n,independent_masks_by_size=counts,masks_containing0_by_size=anchored,
        all_masks_including_empty=sum(counts),all_nonempty_masks=sum(counts)-1,
        masks37=counts[37],bits37=math.log2(counts[37]),masks41=counts[41],
        maximal_masks37=maximal37,all_mask_bits=math.log2(sum(counts)),
        tiny_boolean_masks_checked=tiny,meaning='Fixed read-set shapes only, before data. NOT feasible fitted roots or independent witnesses; unused mask completions overcount keys.',
        affects_frozen_search=False)
    (HERE/'readset_counts.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items()if not isinstance(v,list)})


if __name__=='__main__':main()
