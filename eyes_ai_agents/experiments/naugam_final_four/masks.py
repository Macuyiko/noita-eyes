"""Classify forty-head masks in the step-41 cycle, modulo deck rotation."""
from itertools import combinations
from math import comb

def classify():
    # The 40 gaps are >=2, leaving 3 spare slots. Their cyclic positions encode the mask.
    shapes=set()
    from itertools import combinations_with_replacement
    for spare in combinations_with_replacement(range(40),3):
        # Canonicalize using only rotations beginning with a marked gap.
        shapes.add(min(tuple(sorted((x-h)%40 for x in spare)) for h in spare))
    counts=[0,0]
    full=set(range(41))
    windows=[{(h+i)%83 for i in full} for h in range(83)]
    for spare in shapes:
        head=0
        mask=set()
        for i in range(40):
            mask.add(head)
            head=(head+41*(2+spare.count(i)))%83
        assert len(mask)==40 and head==0
        shifted={(h+41)%83 for h in mask}
        assert mask.isdisjoint(shifted)
        addable=any(all((h+j)%83 not in mask for j in (0,-41,41)) for h in range(83))
        assert addable==any(mask<=w for w in windows)==(len(set(spare))<3)
        counts[int(addable)]+=1
    assert counts==[247,40] and len(shapes)*40==comb(42,3)
    return dict(irregular_maximal_shapes=counts[0],extendible_shapes=counts[1],rotations_per_shape=83)

if __name__=='__main__':
    print(classify())
