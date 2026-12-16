"""Schedule-independent necessary condition for a common deterministic slot cycle."""

import hashlib
from itertools import permutations
import json
from pathlib import Path
import random

from crib_seed_unknown_classes import rows_for


def census(rows,start,n):
    positions=[{i for row in rows for i in range(start,len(row)) if row[i]==c} for c in range(n)]
    result=[]
    for length in range(1,n+1):
        pool=[]
        for c,observed in enumerate(positions):
            residues={i%length for i in observed}
            if all((t+1)%length not in residues for t in residues):pool.append(c)
        result.append(pool)
    return result


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json'
    rows=list(json.loads(corpus.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    scans=[census(rows,s,83) for s in (0,1)]
    for s,scan in enumerate(scans):
        print('frame',s,'surviving lengths',[i for i,x in enumerate(scan,1) if len(x)>=i])
    # Equivalent direct pair-of-offsets test; retains a concrete conflicting
    # pair per ineligible symbol, except L=1 where a single sighting suffices.
    evidence={}
    for length,pool in enumerate(scans[0],1):
        excluded={}
        for c in range(83):
            offsets=sorted({i for row in rows for i,x in enumerate(row) if x==c})
            bad=next(((a,b) for a in offsets for b in offsets if (b-a-1)%length==0),None)
            assert (bad is None)==(c in pool)
            if bad is not None:excluded[c]=bad
        evidence[length]=excluded
    # Real unguarded four-cycle projection: minimum head count, allowed
    # double-producing ordered input pairs, and one compatible placement.
    residues=[{i%4 for row in rows for i,c in enumerate(row) if c==x} for x in range(83)]
    fits=[]
    def place(options,chosen):
        if len(chosen)==4:return chosen
        for c in options[len(chosen)]:
            if c not in chosen:
                ans=place(options,chosen+[c])
                if ans:return ans
        return None
    for mask in range(1,16):
        heads={h for h in range(4) if mask>>h&1}
        options=[[c for c,r in enumerate(residues) if all((p+t)%4 in heads for t in r)] for p in range(4)]
        labels=place(options,[])
        if labels:fits.append(dict(heads=sorted(heads),labels=labels,doubles=sum((p+1)%4 in heads for p in heads)))
    print('four-cycle minimum',min(len(x['heads']) for x in fits),min(x['doubles'] for x in fits))
    seeds={}
    for seed in range(1602763853,1602763869):
        base=rows_for(seed)[0];remaining=set(range(83));untouched=[]
        while remaining:
            p=min(remaining);cycle=[]
            while p in remaining:remaining.remove(p);cycle.append(p);p=base[p]
            if min(cycle)>=16:untouched.append(cycle)
        seeds[seed]=untouched
    print('sample',[(k,[len(c) for c in v]) for k,v in seeds.items()])
    # Uniform-permutation formula cross-check on all small tables.
    for n in range(2,8):
        counts=[0]*(n+1)
        for perm in permutations(range(n)):
            remaining=set(range(n));required=0
            while remaining:
                p=min(remaining);required=max(required,p+1)
                while p in remaining:remaining.remove(p);p=perm[p]
            for m in range(required,n+1):counts[m]+=1
        assert all(n*counts[m]==m*counts[n] for m in range(n+1))
    # Physical common-root guarded fixtures with an arbitrary untouched cycle.
    rng=random.Random(1641);controls=[]
    for length in range(2,84):
        root=rng.sample(range(83),83)
        moves=[list(range(1,length))+[0]+rng.sample(range(length,83),83-length) for _ in range(2)]
        heads=list(range(0,length-1,2))
        source=[]
        for row in rows:
            deck=root.copy();ct=[]
            for _ in row:
                h=rng.choice(heads);ct.append(deck[h]);deck=[deck[x] for x in moves[(h//2)%2]]
            source.append(ct)
        # Only the true length is needed here; unobserved slots may also qualify.
        for c in root[:length]:
            res={i%length for row in source for i,x in enumerate(row) if x==c}
            assert not any((t+1)%length in res for t in res)
        controls.append(hashlib.sha256(bytes(root+moves[0]+moves[1])).hexdigest())
    out=dict(eligible=scans,conflicts=evidence,seed_untouched=seeds,four_cycle=fits,controls=controls,
        coordinates='All nine panels raw0 and separately raw1 bodies; shared initial cycle phase; no plaintext or passage ties.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (Path(__file__),corpus,here/'crib_seed_unknown_classes.py')})
    here.joinpath('common_cycle_guard.json').write_text(json.dumps(out))

if __name__=='__main__':main()

