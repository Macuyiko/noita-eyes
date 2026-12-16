"""Two readable intervals on a clock ring. No alignments or plaintext cribs."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]


def rotate(bits, step, n):
    step %= n
    return ((bits << step) | (bits >> (n-step))) & ((1<<n)-1)


def geometry(n,k):
    # Rotation makes the shorter block first; reflection puts the shorter
    # gap after it. Test all nonzero strides modulo reflection as well:
    # flipping just the gap also flips stride. Generate and deduplicate
    # joint (set,stride) through the equivalent time-normalized read sets.
    for a in range(k//2+1):
        for gap in (range(1,n-k) if a else [0]):
            yield a,gap,(1<<a)-1 | (((1<<(k-a))-1)<<(a+gap))


def sight_sets(data,n):
    return {p:{x:tuple(sorted({t%n for t,c in enumerate(row) if t and c==x}))
               for x in set(row[1:])} for p,row in data.items()}


def matching(domains,n):
    owners = [-1]*n
    def assign(x, seen):
        choices = domains[x]
        while choices:
            bit = choices & -choices
            choices ^= bit
            slot = bit.bit_length()-1
            if slot in seen:
                continue
            seen.add(slot)
            if owners[slot]<0 or assign(owners[slot],seen):
                owners[slot]=x
                return True
        return False
    for x in sorted(domains,key=lambda v:domains[v].bit_count()):
        if not assign(x,set()):
            return None
    spare = iter(sorted(set(range(n))-set(domains)))
    return [next(spare) if x<0 else x for x in owners]


def shared_pair_screen(panels,n):
    # Symbol x must occupy one common slot. The right panel's permitted
    # ranks rotate by its phase relative to the left panel's.
    for i,(left,ld) in enumerate(panels):
        for right,rd in panels[i+1:]:
            common = sorted(ld.keys() & rd.keys(),
                            key=lambda x:ld[x].bit_count()*rd[x].bit_count())
            for d in range(n):
                if all(ld[x] & rotate(rd[x],d,n) for x in common):
                    break
            else:
                return left,right
    return None


def execute(data,n,k,first=False,pair_screen=False):
    sights = sight_sets(data,n)
    checks = sorted({times for panel in sights.values() for times in panel.values()},
                    key=lambda t:(-len(t),t))
    result = Counter()
    witnesses = []
    seen = set()
    for a,gap,head in geometry(n,k):
        for s in range(1,n):
            # Normalize motion to +1. Rotating the resulting head set is
            # physically equivalent because initial decks are arbitrary.
            h = sum(1<<j for j in range(n) if head & (1<<((j*s)%n)))
            h = min(rotate(h,r,n) for r in range(n))
            if h in seen:
                continue
            seen.add(h)
            shifted = [rotate(h,t,n) for t in range(n)]
            domains = {}
            for times in checks:
                allowed = shifted[times[0]]
                for t in times[1:]:
                    allowed &= shifted[t]
                if not allowed:
                    break
                domains[times]=allowed
            else:
                decks = {}
                panels = []
                for p,labels in sights.items():
                    panel = {x:domains[t] for x,t in labels.items()}
                    panels.append((p,panel))
                    deck = matching(panel,n)
                    if deck is None:
                        break
                    decks[p]=deck
                else:
                    if pair_screen and shared_pair_screen(panels,n):
                        result['incompatible_pair'] += 1
                        continue
                    for p,row in data.items():
                        assert sorted(decks[p])==list(range(n))
                        assert all(h & (1<<((decks[p].index(x)-t)%n))
                                   for t,x in enumerate(row) if t)
                    witnesses.append(dict(block=a,gap=gap,stride=s,normalized_heads=h,
                                          deck_hashes={p:sha256(bytes(d)).hexdigest()
                                                       for p,d in decks.items()}))
                    result['physical'] += 1
                    if first:
                        witnesses[-1]['normalized_decks'] = decks
                        return dict(counts=result,examined=len(seen),witnesses=witnesses)
                    continue
                result['matching'] += 1
                continue
            result['empty_domain'] += 1
    return dict(counts=result,normalized=len(seen),witnesses=witnesses)


def run():
    raw = (ROOT/'data/corpus.json').read_bytes()
    data = json.loads(raw)['full']
    rng = random.Random(1833)
    # Tiny exhaustive oracle directly reads every permutation in physical
    # coordinates, independent of domain construction and normalization.
    for _ in range(12):
        row = [rng.randrange(5) for i in range(13)]
        got = execute({'x':row},5,2)
        heads = [set(h) for h in ((0,1),(0,2))]
        expected = any(all((deck.index(c)-s*t)%5 in h for t,c in enumerate(row) if t)
                       for h in heads for s in range(1,5) for deck in permutations(range(5)))
        assert bool(got['witnesses'])==expected
    head_list = [0,1,2,6,7]
    plant = {}
    for name in ('a','b'):
        deck = rng.sample(range(13),13)
        plant[name] = [deck[(3*t+rng.choice(head_list))%13] for t in range(120)]
    assert execute(plant,13,5)['witnesses']
    deck = rng.sample(range(13),13)
    shared = {p:[deck[(3*t+phase+rng.choice(head_list))%13] for t in range(120)]
              for p,phase in zip(('a','b','c'),(0,4,8))}
    assert execute(shared,13,5,pair_screen=True)['witnesses']
    k37 = execute(data,83,37)
    low,high = 37,83
    decisions = {}
    while high-low>1:
        k = (high+low)//2
        outcome = execute(data,83,k,True)
        decisions[k] = outcome
        if outcome['witnesses']:
            high=k
        else:
            low=k
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='zero-based, body raw[1:end)',k37=k37,minimum=high,
                decisions=decisions, shared_pair_test=execute(data,83,high,pair_screen=True),
                stationary_minimum=max(len(set(r[1:])) for r in data.values()))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
