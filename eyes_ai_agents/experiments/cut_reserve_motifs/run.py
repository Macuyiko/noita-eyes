from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
WIDTH = 9


def signature(row):
    seen = {}
    return tuple(seen.setdefault(x,len(seen)) for x in row)


def words(k, shift):
    def visit(deck, live, heads, bits):
        if len(bits) == WIDTH-1:
            yield live,heads,bits
            return
        cut = deck[-shift:]+deck[:-shift]
        next_live = live+(sum(1<<x for x in cut[:k]),)
        for bit in (0,1):
            after = cut if bit==0 else cut[:k]+cut[k:][::-1]
            yield from visit(after,next_live,heads+(after[:k],),bits+(bit,))

    start = tuple(range(N))
    yield from visit(start,((1<<k)-1,),(start[:k],),())


def witness(pattern, k, layouts):
    locations = [tuple(i for i,x in enumerate(pattern) if x==card)
                 for card in range(max(pattern)+1)]
    for live,heads,bits in layouts:
        options = []
        for card,times in enumerate(locations):
            allowed = live[times[0]]
            for t in times[1:]:
                allowed &= live[t]
            if not allowed:
                break
            choices = []
            while allowed:
                slot = allowed & -allowed
                allowed ^= slot
                initial = slot.bit_length()-1
                requested = [0,0]
                for t in times:
                    if t<len(bits):
                        requested[bits[t]] |= 1<<heads[t].index(initial)
                if not requested[0]&requested[1]:
                    choices.append((slot,*requested))
            if not choices:
                break
            options.append((card,choices))
        else:
            options.sort(key=lambda item:len(item[1]))

            def assign(i, occupied, zeros, ones):
                if i==len(options):
                    return ()
                card,choices = options[i]
                for slot,zero,one in choices:
                    if slot&occupied or zero&ones or one&zeros:
                        continue
                    rest = assign(i+1,occupied|slot,zeros|zero,ones|one)
                    if rest is not None:
                        return ((card,slot.bit_length()-1),)+rest
                return None

            allocation = assign(0,0,0,0)
            if allocation is not None:
                return bits,allocation
    return None


def replay(pattern, k, shift, certificate):
    bits,allocation = certificate
    position = dict(allocation)
    assert len(set(position.values()))==len(position)
    classes = {}
    for t,card in enumerate(pattern):
        head = position[card]
        assert head<k
        if t<len(bits):
            assert classes.setdefault(head,bits[t])==bits[t]
            for eye,p in position.items():
                p = (p+shift)%N
                position[eye] = N+k-1-p if bits[t] and p>=k else p


def plant():
    rng = Random(554)
    hashes = []
    for k,shift in ((4,27),(7,35),(25,29),(40,42),(41,41)):
        layouts = list(words(k,shift))
        reset = rng.sample(range(N),N)
        classes = [rng.randrange(2) for _ in range(k)]
        hashes.append(sha256(bytes(reset+classes)).hexdigest())
        for _ in range(20):
            deck = reset.copy()
            row = []
            for t in range(WIDTH):
                head = rng.randrange(k)
                row.append(deck[head])
                deck = deck[-shift:]+deck[:-shift]
                if classes[head]:
                    deck[k:] = reversed(deck[k:])
            pattern = signature(row)
            cert = witness(pattern,k,layouts)
            assert cert is not None
            replay(pattern,k,shift,cert)
    return hashes


def motifs(rows,first):
    found = {}
    for name,row in rows.items():
        for i in range(first,len(row)-WIDTH+1):
            pattern = signature(row[i:i+WIDTH])
            if max(pattern)<6:
                found.setdefault(pattern,(name,i,i+WIDTH))
    return found


if __name__ == "__main__":
    plants = plant()
    source = ROOT/"data/corpus.json"
    parent = ROOT/"experiments/cut_reserve_reverse/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior = json.loads(parent.read_bytes())["results"]
    cache = {}
    result = {}
    for first in (0,1):
        patterns = motifs(rows,first)
        assert motifs({n:[(17*x+5)%N for x in r] for n,r in rows.items()},first)==patterns
        ordered = sorted(patterns,key=lambda p:(max(p),p))
        failures,survivors = [],[]
        for k,shift in prior[str(first)][1]:
            reflected = min(shift,N-shift)
            key = (k,reflected,tuple(ordered))
            if key not in cache:
                layouts = list(words(k,reflected))
                rejected = None
                for pattern in ordered:
                    cert = witness(pattern,k,layouts)
                    if cert is None:
                        rejected = pattern
                        break
                    replay(pattern,k,reflected,cert)
                    bits,allocation = cert
                    replay(pattern,k,N-reflected,(bits,[(c,(k-1-s)%N) for c,s in allocation]))
                cache[key] = rejected
            rejected = cache[key]
            if rejected is None:
                survivors.append((k,shift))
            else:
                failures.append((k,shift,patterns[rejected],rejected))
        result[first] = dict(patterns=len(ordered),failures=failures,survivors=survivors)
        print(first,len(ordered),len(failures),len(survivors),flush=True)
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
              for p in (source,parent,HERE/"PLAN.md",Path(__file__))}
    (HERE/"result.json").write_text(json.dumps(dict(result=result,hashes=hashes,plants=plants),indent=2)+"\n")
