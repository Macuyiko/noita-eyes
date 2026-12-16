"""Sound shared-head and occupancy propagation for frozen N1844 settings."""
import hashlib
import json
import random
from pathlib import Path
from naugam_ordinal_fork import ALL, rotate

HERE = Path(__file__).resolve().parent


def prune(states):
    single = 0
    union = 0
    for v in states:
        if not v:
            return False
        union |= v
        if not v & (v-1):
            if single & v:
                return False
            single |= v
    if union != ALL:
        return False
    for c,v in enumerate(states):
        if v & (v-1):
            states[c] &= ~single
            if not states[c]:
                return False
    return True


def run(panels, params, truth=None, rounds=12):
    g,a,s,k = params
    root = [ALL]*83
    for j,p in enumerate(panels):
        root[p[0]] = 1 << (a+j*g)
    window = (1<<k)-1
    grid = [[[ALL]*83 for _ in range(len(p)+1)] for p in panels]
    last = None
    for turn in range(rounds):
        for j,p in enumerate(panels):
            grid[j][0] = root
            for forward in (True,False):
                for t in (range(len(p)) if forward else reversed(range(len(p)))):
                    left,right = grid[j][t:t+2]
                    label = p[t]
                    heads = left[label] & window & rotate(right[label],g-s)
                    if not heads:
                        return dict(status='NO',panel=j,t=t,round=turn+1,reason='head')
                    passive = rotate(heads,-g)
                    # A different label can stay if some candidate swap misses its slot.
                    stay = ALL
                    if heads.bit_count() <= 2:
                        forbidden = ALL
                        remaining = heads
                        while remaining:
                            bit = remaining & -remaining
                            remaining -= bit
                            forbidden &= bit | rotate(bit,-g)
                        stay ^= forbidden
                    if forward:
                        right[label] &= rotate(heads,s-g)
                        for c,v in enumerate(left):
                            if c != label:
                                right[c] &= rotate((v & stay) | rotate(v & passive,g),s)
                        dest = right
                    else:
                        left[label] &= heads
                        for c,v in enumerate(right):
                            if c != label:
                                pre = rotate(v,-s)
                                left[c] &= (pre & stay) | rotate(pre & heads,-g)
                        dest = left
                    if not prune(dest):
                        return dict(status='NO',panel=j,t=t,round=turn+1,reason='occupancy')
            if truth is not None:
                assert all(mask >> pos & 1 for states,positions in zip(grid[j],truth[j])
                           for mask,pos in zip(states,positions))
        size = sum(v.bit_count() for section in grid for states in section for v in states)
        if size == last:
            return dict(status='fixed point',round=turn+1,size=size)
        last = size
    return dict(status='cap',round=rounds,size=last)


def direct_prefix(panels, params):
    # Independent forward check. Enumerate the actual physical swap for each
    # legal emitted position, retaining every possible position of each card.
    g,a,s,k = params
    pinned = {p[0]:a+j*g for j,p in enumerate(panels)}
    free = set(range(83))-set(pinned.values())
    for j,p in enumerate(panels):
        slots = [{pinned[c]} if c in pinned else free.copy() for c in range(83)]
        for t,label in enumerate(p):
            heads = slots[label] & set(range(k))
            if not heads:
                return [j,t]
            if len(heads)==1:
                h = next(iter(heads))
                if any(c!=label and v=={h} for c,v in enumerate(slots)):
                    return [j,t]
            # For each possible initial position r of another card, the swap
            # carries it along for h=r+g, otherwise it stays whenever h!=r.
            allowed = {}
            for r in range(83):
                positions = set()
                for h in heads:
                    if h!=r:
                        dest = h if r==(h-g)%83 else r
                        positions.add((dest+s)%83)
                allowed[r] = positions
            slots = [{(h-g+s)%83 for h in heads} if c==label else
                     set().union(*(allowed[r] for r in v)) for c,v in enumerate(slots)]
            if any(not v for v in slots):
                return [j,t]
    return None


def main():
    source = HERE.parent/'data/corpus.json'
    prev = HERE/'naugam_ordinal_fork.json'
    data = json.loads(source.read_bytes())
    panels = [data['full'][s] for s in data['names']]
    candidates = json.loads(prev.read_bytes())['target']['matched']
    rng = random.Random(1845)
    results = []
    for params in candidates:
        g,a,s,k = params
        root = rng.sample(range(83),83)
        ct,paths = [],[]
        for j,p in enumerate(panels):
            deck = root[:]
            row,path = [],[]
            for t in range(len(p)+1):
                path.append([deck.index(c) for c in range(83)])
                if t == len(p):
                    break
                h = a+j*g if t==0 else rng.randrange(k)
                row.append(deck[h])
                m = (h-g)%83
                deck[h],deck[m] = deck[m],deck[h]
                deck = deck[-s:]+deck[:-s]
            ct.append(row)
            paths.append(path)
        # One full bidirectional pass checks every true trajectory, including boundary reads.
        plant = run(ct,params,paths,rounds=1)
        assert plant['status']!='NO'
        target = run(panels,params)
        control = [[p[0],*p[1+len(p[1:])//2:],*p[1:1+len(p[1:])//2]] for p in panels]
        shifted = run(control,params)
        results.append(dict(params=params,target=target,control=shifted,plant=plant,
                            direct_forward_failure=direct_prefix(panels,params),
                            root_sha256=hashlib.sha256(bytes(root)).hexdigest()))
    return dict(cases=results,coords=data['coordinates'],seed=1845,
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [source,prev,Path(__file__),HERE/'naugam_ordinal_fork.py']})


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
