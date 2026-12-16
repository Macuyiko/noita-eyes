"""Enumerate possible switch slot pairs from the late constraints, before fitting other slots."""
from functools import lru_cache
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib,json,time
from triple_contiguous_projection import here,src,catalog,head_shapes
from triple_two_intervals import interval_masks,rot,ALL
def run():
    masks=[(s,h,sum(1<<j for j in range(83) if h>>(s*j%83)&1)) for s,h in interval_masks()]
    @lru_cache(None)
    def support(shape):
        bits=0
        for i,(_,_,mask) in enumerate(masks):
            v=mask
            for j in shape:v&=rot(mask,-j)
            if v:bits|=1<<i
        return bits
    @lru_cache(None)
    def shifts(mid,shape):
        v=ALL
        for j in shape:v&=rot(masks[mid][2],-j)
        return tuple(i for i in range(83) if v>>i&1)
    geometries=set();stats=Counter();counts=Counter()
    for it in json.loads(catalog.read_bytes())['placements']:
        g=head_shapes(it)
        if not g:continue
        hs,parts,dirs,reads,ordinary,rare=g
        shapes=[tuple(sorted(x|y)) for x,y in zip(ordinary,rare)]
        bits=(1<<len(masks))-1
        for shape in sorted(shapes,key=len,reverse=True):
            if len(shape)>1:bits&=support(tuple(v-shape[0] for v in shape))
            if not bits:break
        if not bits:continue
        # Both projected swaps are fixed by the E4 chart. Include the
        # trigger in the enumeration only when its component is already fixed.
        a,b=sorted((x,y) for x,y in hs[0].items() if x<y)
        terms=[dirs[0,c] for c in a+b]
        qt,qz=dirs[0,26]
        comp=sorted(set(i for i,z in terms)|{qt})
        while bits:
            bit=bits&-bits;mid=bit.bit_length()-1;bits-=bit
            counts[mid]+=1
            vals=[shifts(mid,shapes[i]) for i in comp]
            for nums in product(*vals):
                translate=dict(zip(comp,nums))
                A,B,C,D=[(translate[i]+z+10)%83 for i,z in terms]
                if len({A,B,C,D})!=4:continue
                q=(translate[qt]+qz+10)%83
                if q in (A,B,C,D):continue
                p1,p2=sorted((tuple(sorted((A,B))),tuple(sorted((C,D)))))
                geometries.add((mid,*p1,*p2,q))
    res=dict(masks=[(s,str(h),str(m)) for s,h,m in masks],counts=counts,geometries=sorted(geometries),coords='raw0 N1449 minimal schedule; necessary component-translation placements only',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,catalog,Path(__file__),here/'triple_two_intervals.py',here/'triple_contiguous_projection.py')})
    print('mask counts',counts,'distinct rules',len(geometries))
    (here/'triple_rule_geometry.json').write_text(json.dumps(res))
if __name__=='__main__':run()
