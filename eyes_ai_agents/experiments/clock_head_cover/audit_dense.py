"""Numpy enumeration of the five dense patterns and exact cap-42 extension."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def dense_numpy(shapes, order, width):
    n=83
    translate = [[sum(1<<((r-t)%n) for t in shape) for r in range(n)] for shape in shapes]
    gauge,a,b,c,d = [translate[idx] for idx in order]
    off = (1<<64)-1
    make = lambda xs: np.array(xs,dtype=np.uint64)
    second,third = np.meshgrid(np.arange(n),np.arange(n),indexing='ij')
    valid = (second>0)&(third>0)&(second!=third)
    packed = [c[i]|d[j] for i in range(n) for j in range(n)]
    lower = make([x&off for x in packed]).reshape(n,n)
    upper = make([x>>64 for x in packed]).reshape(n,n)
    hits, min_union = [],83
    assignment_counts = Counter()
    for i in range(1,n):
        for j in range(1,n):
            if j==i:
                continue
            base=gauge[0]|a[i]|b[j]
            possibilities = valid & (second!=i)&(third!=i)&(second!=j)&(third!=j)
            counts = np.bitwise_count(lower|np.uint64(base&off))+np.bitwise_count(upper|np.uint64(base>>64))
            best = int(counts[possibilities].min())
            min_union=min(min_union,best)
            if best>width:
                continue
            for r,s in np.argwhere(possibilities&(counts<=width)):
                mask=base|c[int(r)]|d[int(s)]
                assignment_counts[mask.bit_count()] += 1
                hits.append((i,j,int(r),int(s),mask))
    return min_union,hits,translate,assignment_counts


def check_cover(candidates, translate, kept, width):
    meter = Counter()
    rest = [c for c in range(83) if c not in kept]
    allset = set(range(83))
    mask_cache = {}
    for a,b,c,d,head in candidates:
        missing_rank = allset-{0,a,b,c,d}
        remaining = width-head.bit_count()
        raw_options = {}
        for label in rest:
            options = [(r,translate[label][r]&~head) for r in missing_rank
                       if (translate[label][r]&~head).bit_count()<=remaining]
            if not options:
                meter['no_label'] += 1
                break
            raw_options[label]=options
        if len(raw_options)!=len(rest):
            continue
        meter['requires_filler_scan'] += 1
        free = [r for r in allset if not head&(1<<r)]
        if head not in mask_cache:
            mask_cache[head] = [sum(1<<u for u in pair) for pair in combinations(free,remaining)]
        for filler in mask_cache[head]:
            meter['fillers'] += 1
            options = {c:[r for r,bits in other if not (bits&~filler)]
                      for c,other in raw_options.items()}
            if any(not a for a in options.values()):
                continue
            placed = {}

            def augment(c,seen):
                for r in options[c]:
                    if r in seen:
                        continue
                    seen.add(r)
                    if r not in placed or augment(placed[r],seen):
                        placed[r]=c
                        return True
                return False

            if all(augment(c,set()) for c in sorted(options,key=lambda x:len(options[x]))):
                meter['fits'] += 1
    return meter


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(blob)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    prior=(HERE/'result.json').read_bytes()
    receipt=json.loads(prior)
    assert sha256(blob).hexdigest()==receipt['corpus_sha256']
    records=[]
    for offset, recorded in enumerate(receipt['dense']):
        shapes=[set() for _ in range(83)]
        for row in full.values():
            for t,c in enumerate(row[offset:]):
                shapes[c].add(t%83)
        order=sorted(range(83),key=lambda x:(-len(shapes[x]),x))[:5]
        assert order==recorded['labels']
        exact,hits,translate,counts=dense_numpy(shapes,order,42)
        assert exact==recorded['minimum']
        remaining=check_cover(hits,translate,order,42)
        assert not remaining['fits']
        item=dict(offset=offset,dense_minimum=exact,dense_assignments_by_width=counts,
                  cap_42_extension=remaining)
        print(item,flush=True)
        records.append(item)
    output=dict(prior_sha256=sha256(prior).hexdigest(),source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                results=records)
    (HERE/'dense_audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
