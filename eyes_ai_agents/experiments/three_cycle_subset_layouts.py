"""Class-preserving extensions of subsets of the saturated three-cycle layouts."""
import hashlib
import itertools
import json
from pathlib import Path
import random

from three_cycle_saturated import ROOT,geometries,masks,expand
from three_cycle_card_paths import prepare,run
from three_cycle_card_matching import match


def extensions(H,a,b):
    # Occupied branching destinations suffice to describe which moves are safe.
    marked=sorted({a[h] for h in range(len(a)) if a[h]!=b[h] and H>>a[h]&1})
    return {H^sum(1<<j for j in sub) for n in range(len(marked)+1) for sub in itertools.combinations(marked,n)}


def verify_small():
    count=0
    for n in (5,7,9):
        for p,q,w in geometries(n):
            a,b=expand(p,q,w)
            for H in masks(a,b,w):
                options=extensions(H,a,b)
                U=H
                while U:
                    # For every used head and every class legal on the subset,
                    # that exact class must also be legal on the extension.
                    def valid(M):
                        return U&M==U and all(
                            not (U>>h&1) or all(U>>m[h]&1 or not (M>>m[h]&1) for m in (a,b))
                            for h in range(n))
                    assert any(valid(M) for M in options)
                    count+=1
                    U=(U-1)&H
    return count


def main():
    source=ROOT/'data/corpus.json'
    rows=list(json.loads(source.read_text())['full'].values())
    rng=random.Random(1921)
    order=rng.sample(range(6),6)
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    cohorts=[(rows,0),(rows,1),(ctrl,0),(ctrl,1)]
    inputs=[prepare(r) for r,f in cohorts]
    survivors=[[] for _ in cohorts]
    count={};single=[0]*4
    for p,q,w in geometries(83):
        a,b=expand(p,q,w)
        candidates=set()
        for H in masks(a,b,w):candidates.update(extensions(H,a,b))
        for M in sorted(candidates):
            k=M.bit_count()
            count[k]=count.get(k,0)+1
            case=[p,q,w,M]
            for i,(r,f) in enumerate(cohorts):
                if run(inputs[i],f,*case)!=-1:continue
                single[i]+=1
                if match(r,f,*case)==83:survivors[i].append(case)
    path=Path(__file__)
    small=verify_small()
    print(count,single,[len(z) for z in survivors],small,flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(widths=count,single=single,survivors=survivors,small=small,order=order,coordinates='All nine panels raw0/raw1 then shared 16-cell reorder in both frames. Previously exposed.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,path.with_name('three_cycle_saturated.py'),path.with_name('three_cycle_card_paths.py'),path.with_name('three_cycle_card_matching.py'))})))
if __name__=='__main__':main()
