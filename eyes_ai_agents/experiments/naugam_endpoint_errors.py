"""Lower bound disagreements of the other endpoint after optimal private relabeling."""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from naugam_opposite_endpoint import root


def cover(edges):
    # Minimum vertex cover on a path equals its maximum disjoint-edge count.
    used = -1
    result = 0
    for i,required in enumerate(edges):
        if required and i>used:
            result += 1
            used = i+1
    return result


def lower(row,n):
    cost = np.zeros((n,n),dtype=int)
    for c in range(n):
        sites = [i for i,v in enumerate(row) if v==c]
        interiors = [set(row[a+1:b]) for a,b in zip(sites,sites[1:])]
        for x in range(n):
            cost[c,x] = len(sites) if x==c else cover(
                len(v)<=n-3 and x not in v for v in interiors)
    a,b = linear_sum_assignment(cost)
    return int(cost[a,b].sum())


if __name__ == '__main__':
    for length in range(7):
        for edges in itertools.product((0,1), repeat=length):
            expected = min(sum(mask) for mask in itertools.product((0,1),repeat=length+1)
                           if all(not e or mask[i] or mask[i+1] for i,e in enumerate(edges)))
            assert cover(edges)==expected
    # Exact active/passive label matching on all four-card short tapes bounds the relaxation.
    for row in itertools.product(range(4),repeat=5):
        bound = lower(row,4)
        deck = list(range(4))
        freq = np.zeros((4,4),dtype=int)
        for c in row:
            i = deck.index(c)
            j = (i+1)%4
            freq[c,deck[j]] += 1
            deck[i],deck[j] = deck[j],deck[i]
        a,b = linear_sum_assignment(-freq)
        assert bound<=len(row)-int(freq[a,b].sum())
    source = root/'data/corpus.json'
    full = json.loads(source.read_bytes())['full']
    results = {s:{n:lower(row[s:],83) for n,row in full.items()} for s in (0,1)}
    print(results,[sum(v.values()) for v in results.values()])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(bounds=results,
        coordinates='All raw[start,end) per-panel bijective relabeling; model lower bound, no fitting on plaintext.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))}),indent=1))
