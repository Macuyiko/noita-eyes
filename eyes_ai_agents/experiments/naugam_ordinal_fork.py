"""Single-card reachability for the ordered-header explanation of the E4/E5 fork."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALL = (1 << 83) - 1
WINDOW = (1 << 41) - 1


def rotate(x, k):
    k %= 83
    return ((x << k) & ALL) | (x >> (83-k))


def check(panels, stride, offset, s):
    d = -stride
    partners = rotate(WINDOW, d)
    for index,p in enumerate(panels):
        first = offset + stride*index
        for other,q in enumerate(panels):
            spot = offset + stride*other
            if spot == first:
                spot += d
            elif (first+d)%83 == spot:
                spot -= d
            mask = 1 << ((spot+s)%83)
            for t,ct in enumerate(p[1:],1):
                if ct == q[0]:
                    mask = rotate(mask & WINDOW,d+s)
                else:
                    # An un-emitted card either stays or is the passive partner.
                    mask = rotate(mask,s) | rotate(mask & partners,s-d)
                if not mask:
                    return [index,other,t]
    return None


def joint(data, stride, offset, s, width):
    window = (1 << width)-1
    d = -stride
    domains = [ALL]*83
    for index,p in enumerate(data):
        h = offset + index*stride
        mate = (h+d)%83
        domains[p[0]] &= 1 << h
        for card in range(83):
            mask = ALL
            for symbol in reversed(p[1:]):
                mask = rotate(mask,-s)
                if symbol == card:
                    mask = rotate(mask,-d) & window
                else:
                    mask |= rotate(mask & window,d)
                if not mask:
                    return False
            mask = rotate(mask,-s)
            if ((mask>>h) ^ (mask>>mate)) & 1:
                mask ^= (1<<h) | (1<<mate)
            domains[card] &= mask
            if not domains[card]:
                return False
    owner = {}
    def place(card,seen):
        options = domains[card]
        while options:
            bit = options & -options
            options -= bit
            if bit in seen:
                continue
            seen.add(bit)
            if bit not in owner or place(owner[bit],seen):
                owner[bit] = card
                return True
        return False
    return all(place(c,set()) for c in sorted(range(83),key=lambda c:domains[c].bit_count()))


def main():
    source = HERE.parent/'data/corpus.json'
    corpus = json.loads(source.read_bytes())
    panels = [corpus['full'][s] for s in corpus['names']]
    rng = random.Random(1844)
    planted_keys = []
    for stride in range(1,6):
        offset = rng.randrange(41-8*stride)
        s = rng.randrange(83)
        root = rng.sample(range(83),83)
        planted_keys.append(dict(stride=stride,offset=offset,s=s,root_sha256=hashlib.sha256(bytes(root)).hexdigest()))
        plant = []
        for j,p in enumerate(panels):
            deck = root[:]
            ct = []
            for t in range(len(p)):
                h = offset+j*stride if t==0 else rng.randrange(41)
                ct.append(deck[h])
                g = (h-stride)%83
                deck[h],deck[g] = deck[g],deck[h]
                deck = deck[-s:] + deck[:-s]
            plant.append(ct)
        assert check(plant,stride,offset,s) is None
        assert joint(plant,stride,offset,s,41)
    def scan(data):
        counts = Counter()
        survivors = []
        failures = []
        for stride in range(1,6):
            for offset in range(41-8*stride):
                for s in range(83):
                    failure = check(data,stride,offset,s)
                    counts[stride] += 1
                    if failure is None:
                        survivors.append([stride,offset,s])
                    else:
                        failures.append([stride,offset,s,*failure])
        guarded = []
        matched = []
        for g,a,s in survivors:
            width = min(41,(s-g)%83,83-(s-g)%83)
            if a+8*g < width:
                guarded.append([g,a,s,width])
                if joint(data,g,a,s,width):
                    matched.append([g,a,s,width])
        return dict(tested=counts,survivors=survivors,failures=failures,guarded=guarded,matched=matched)
    control = [[p[0],*p[1+len(p[1:])//2:],*p[1:1+len(p[1:])//2]] for p in panels]
    return dict(target=scan(panels),control=scan(control),plants=planted_keys,plant_seed=1844,
                coords=corpus['coordinates'],hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                                    for p in (source,Path(__file__))})


if __name__ == '__main__':
    print(json.dumps(main(),separators=(',',':')))
