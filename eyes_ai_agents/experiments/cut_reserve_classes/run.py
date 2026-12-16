from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
WIDTH = 18


def signature(row):
    ids = {}
    return tuple(ids.setdefault(card,len(ids)) for card in row)


def select(rows):
    result = {}
    for name,row in rows.items():
        for i in range(1,len(row)-WIDTH+1):
            window = row[i:i+WIDTH]
            if len(set(window))<=WIDTH-4:
                result.setdefault(signature(window),(name,i,i+WIDTH))
    return result


def masks(k):
    return [[sum(1<<m for m in range(1<<k) if (m>>h)&1==bit)
             for h in range(k)] for bit in (0,1)]


def replay(pattern,k,shift,entry,mask):
    slots = dict(entry)
    for eye in pattern:
        head = slots[eye]
        assert head<k
        flip = (mask>>head)&1
        for card,p in slots.items():
            p = (p+shift)%N
            slots[card] = N+k-1-p if flip and p>=k else p


def compatible(pattern,k,shift,incoming):
    width = len(pattern)
    labels = max(pattern)+1
    times = [tuple(i for i,x in enumerate(pattern) if x==card) for card in range(labels)]
    choices_by_head = masks(k)
    domains = [(1<<N)-1]*labels
    found = 0
    visits = 0

    def complete(heads,bits):
        nonlocal found
        options = []
        possible = incoming&~found
        for card,positions in enumerate(times):
            remaining = domains[card]
            choices = []
            union = 0
            while remaining:
                bit = remaining&-remaining
                remaining ^= bit
                entry = bit.bit_length()-1
                allowed = possible
                for t in positions:
                    if t<width-1:
                        allowed &= choices_by_head[bits[t]][heads[t].index(entry)]
                if allowed:
                    choices.append((entry,allowed))
                    union |= allowed
            possible &= union
            if not possible:
                return
            options.append((card,choices))
        while possible:
            mask = possible&-possible
            possible ^= mask
            legal = [[slot for slot,flags in choices if flags&mask] for _,choices in options]
            owner = {}

            def assign(card,visited):
                for slot in legal[card]:
                    if slot not in owner:
                        owner[slot] = card
                        return True
                for slot in legal[card]:
                    if slot not in visited:
                        visited.add(slot)
                        if assign(owner[slot],visited):
                            owner[slot] = card
                            return True
                return False

            if all(assign(card,set()) for card in sorted(range(labels),key=lambda c:len(legal[c]))):
                found |= mask
                replay(pattern,k,shift,[(card,slot) for slot,card in owner.items()],
                       mask.bit_length()-1)

    def traverse(deck,live,heads,bits):
        nonlocal visits
        visits += 1
        t = len(bits)
        card = pattern[t]
        before = domains[card]
        domains[card] &= live
        if domains[card]:
            if t==width-1:
                complete(heads,bits)
            else:
                cut = deck[-shift:]+deck[:-shift]
                next_live = sum(1<<x for x in cut[:k])
                for bit in (0,1):
                    if found==incoming:
                        break
                    after = cut if bit==0 else cut[:k]+cut[k:][::-1]
                    traverse(after,next_live,heads+(after[:k],),bits+(bit,))
        domains[card] = before

    deck = tuple(range(N))
    traverse(deck,(1<<k)-1,(deck[:k],),())
    return found,visits


def plant():
    rng = Random(559)
    hashes = []
    for k,s in ((8,26),(9,27),(10,30)):
        initial = rng.sample(range(N),N)
        mask = rng.randrange(1<<k)
        hashes.append(sha256(bytes(initial)+mask.to_bytes(2,"little")).hexdigest())
        for _ in range(3):
            deck = initial.copy()
            row = []
            for t in range(WIDTH):
                head = rng.randrange(k)
                row.append(deck[head])
                deck = deck[-s:]+deck[:-s]
                if mask>>head&1:
                    deck[k:] = reversed(deck[k:])
            assert compatible(signature(row),k,s,1<<mask)[0]==1<<mask
    assert compatible((0,0),8,26,(1<<256)-1)[0]==0
    return hashes


if __name__=="__main__":
    plants = plant()
    source = ROOT/"data/corpus.json"
    parent = ROOT/"experiments/cut_reserve_splits/result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    patterns = select(raw)
    assert patterns==select({n:[(17*x+5)%N for x in r] for n,r in raw.items()})
    order = sorted(patterns,key=lambda p:(max(p),p))
    prior = json.loads(parent.read_bytes())["results"]
    results = {}
    for params,case in prior.items():
        k,shift = map(int,params.split(","))
        if not 8<=k<=10 or case["status"]!="UNKNOWN":
            continue
        allowed = (1<<(1<<k))-1
        trail = []
        for motif in order:
            allowed,visits = compatible(motif,k,shift,allowed)
            trail.append(dict(raw=patterns[motif],remaining=allowed.bit_count(),visits=visits))
            if not allowed:
                break
        surviving = [m for m in range(1<<k) if allowed>>m&1]
        results[params] = dict(trail=trail,surviving=surviving)
        print(params,len(surviving),sum(x["visits"] for x in trail),flush=True)
    assert len(results)==10 and len(order)==30
    paths = (source,parent,HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,plants=plants,
        hashes=hashes),indent=2)+"\n")
