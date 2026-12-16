"""Enumerate maximal two-interval read masks up to rotation and reflection."""
from collections import Counter
N=83;ALL=(1<<N)-1
def rot(v,s):
    s%=N
    return ((v<<s)|(v>>(N-s)))&ALL
def interval_masks():
    for s in range(1,42):
        seen=set()
        for a in range(1,s+1):
            first=(1<<a)-1
            for b in range(a+1,82):
                mask=first
                for end in range(b,82):
                    new=mask|(1<<end)
                    if new&rot(new,s):break
                    mask=new
                if mask==first:continue
                free=ALL&~(mask|rot(mask,s)|rot(mask,-s))
                if free&(rot(mask,1)|rot(mask,-1)):continue
                if any(mask&~rot((1<<s)-1,i)==0 for i in range(83)):continue
                canonical=min(rot(mask,i) for i in range(83))
                if canonical not in seen:
                    seen.add(canonical)
                    yield s,canonical
if __name__=='__main__':
    masks=list(interval_masks())
    print(len(masks),Counter(s for s,h in masks))
