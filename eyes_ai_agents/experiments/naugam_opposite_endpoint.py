"""Exchange the read endpoint while preserving every position swap.

For head h use h+D in the partner model, D'=-D and the same rotation S.
The unordered slot swaps and rotations are identical. Changing the entry
deck only renames the corresponding card origins. Hence equal CT requires
the passive partner of each active label c to be a fixed label x per panel.
Just after their swap x precedes c on the D-step circle. For x to follow c
at the next c, x must occur in the interior if any third label y is absent:
otherwise c,x,y are unread, and retain cyclic order c,y,x. Normalize away S.
"""
import hashlib
import json
import random
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def certificate(row,n):
    seen = {}
    gaps = {}
    best = None
    for j,c in enumerate(row):
        if c in seen:
            i = seen[c]
            inside = set(row[i+1:j])
            if len(inside)<=n-3:
                # If x is absent too, at least one third y is absent.
                prior = gaps.setdefault(c,[])
                prior.append((i,j,inside))
                common = set(range(n))-{c}
                for k in range(len(prior)-1,-1,-1):
                    common &= prior[k][2]
                    if not common:
                        span = j-prior[k][0]+1
                        if best is None or span<best['span']:
                            best = dict(span=span,card=c,intervals=[
                                [a,b,sorted(v)] for a,b,v in prior[k:]])
                        break
        seen[c] = j
    return best


def calibration():
    rng = random.Random(1959001)
    roots = []
    for d,s in ((1,8),(33,8),(19,21),(82,41)):
        deck = rng.sample(range(83),83)
        roots.append(deck.copy())
        # Initially occupy 41 disjoint neighboring pairs in D-step order.
        partners = {}
        for i in range(0,82,2):
            a,b = deck[(i*d)%83],deck[((i+1)*d)%83]
            partners[a],partners[b] = b,a
        active = []
        passive = []
        for t in range(160):
            pair = rng.randrange(41)
            h = (pair*2*d+t*s)%83
            k = (h+d)%83
            active.append(deck[h])
            passive.append(deck[k])
            deck[h],deck[k] = deck[k],deck[h]
            deck = deck[-s:]+deck[:-s]
        assert [partners[c] for c in passive]==active and certificate(active,83) is None
    return hashlib.sha256(json.dumps(roots).encode()).hexdigest()


if __name__ == '__main__':
    control = calibration()
    source = root/'data/corpus.json'
    full = json.loads(source.read_bytes())['full']
    results = {}
    for start in (0,1):
        for n,row in full.items():
            found = certificate(row[start:],83)
            assert found
            for gap in found['intervals']:
                gap[0] += start
                gap[1] += start
            results[f'{n}/{start}']=found
    print(min(results.items(),key=lambda kv:kv[1]['span']))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='All raw[0,end) and raw[1,end), interval endpoints both sightings included. No model fitting.',
        positive_root_hash=control,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))}),indent=1))
