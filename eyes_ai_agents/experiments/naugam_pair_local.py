"""Localize the 5/37 collision and test its dependence on window width."""
import json
import hashlib
import numpy as np
from naugam_anchor_pairs import HERE,relation,oracle,native


def main():
    src=HERE.parent/'data/corpus.json'
    w=json.loads(src.read_bytes())['full']['W3']
    results=[]
    for d,s in [(9,32),(10,32)]:
        def bad(a,b,k):
            return not relation([w[a:b]],d,s,5,37,k).any()
        # For shorter sequences, arbitrary window entry is allowed again.
        lo,hi=1,len(w)
        while lo<hi:
            mid=(lo+hi)//2
            if any(bad(a,a+mid,37) for a in range(len(w)-mid+1)):hi=mid
            else:lo=mid+1
        windows=[(a,a+lo) for a in range(len(w)-lo+1) if bad(a,a+lo,37)]
        for a,b in windows:
            assert not oracle(w[a:b],d,s,5,37).any()
            assert oracle(w[a+1:b],d,s,5,37).any() and oracle(w[a:b-1],d,s,5,37).any()
        first=next(k for k in range(37,84) if not bad(0,len(w),k))
        results.append(dict(d=d,s=s,windows=windows,first_pair_feasible_width=first))
    # Include pure rotations; reflection pairs cover the 830 ordered settings.
    rejected=[]
    for d in range(42):
        for delta in range(37,47):
            s=(delta-d)%83
            if d==0 and s>41:continue
            k=min(delta,83-delta)
            if not relation([w],d,s,5,37,k).any():rejected.append([d,s,k])
    print(results, 'max-width failures',len(rejected))
    files=[src,HERE/'naugam_pair_local.py',HERE/'naugam_anchor_pairs.py',HERE/'naugam_anchor_pairs.c',native]
    out=dict(results=results,max_width_excluded=rejected,coords='raw0 header inclusive W3 [a,b); retrospective',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    (HERE/'naugam_pair_local.json').write_text(json.dumps(out))


if __name__=='__main__':main()
