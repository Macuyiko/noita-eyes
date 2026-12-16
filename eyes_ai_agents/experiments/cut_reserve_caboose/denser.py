from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

import sparse
from sparse import HERE, ROOT, N, K, SHIFT, exact, groups, options, replay

CAP = 8
WIDTHS = (56,59)


@lru_cache(maxsize=4096)
def placements(row,bits):
    # The final read sees the same arrangement for either final update.
    masks = {}
    layouts = []
    deck = tuple(range(N))
    for t,eye in enumerate(row):
        live = deck[:K]
        mask = sum(1<<slot for slot in live)
        masks[eye] = masks.get(eye,mask)&mask
        if not masks[eye]:
            return None
        layouts.append(live)
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if bits>>t&1:
            deck = deck[:K]+deck[K:][::-1]
    heads = [sum(1<<h for h,p in enumerate(live) if masks[eye]>>p&1)
             for eye,live in zip(row,layouts)]
    return heads


@lru_cache(maxsize=131072)
def original_domains(row,bits,reads):
    result = placements(row,bits)
    return None if result is None else tuple(result[t] for t in reads)


def tail_bits(bits):
    for a,b,c,d in product((0,1),repeat=4):
        yield (bits[0]|(a<<56)|(b<<57),bits[1]|(c<<59)|(d<<60))


def check(rows,bits,gap,ties):
    cards = [placements(row,mask&((1<<(len(row)-1))-1)) for row,mask in zip(rows,bits)]
    if not all(cards):
        return "cards",None
    w,e = cards
    if any(not (w[d+2*(d>=gap)]&w[30+d+2*(d>=gap)]&e[d]&e[35+d]) for d in range(24)):
        return "heads",None
    choices = [options(row,mask) for row,mask in zip(rows,bits)]
    assert all(choices)
    return "exact",exact(rows,bits,ties,choices)


def plant(gap):
    rng = Random(567+gap)
    classes = [0]*(K-1)+[1]
    word = rng.choices(range(K-1),k=24)
    word[19] = K-1
    a,b = [word[:gap]+rng.choices(range(K-1),k=2)+word[gap:] for _ in range(2)]
    inputs = [a+[K-1]*2+rng.choices(range(K-1),k=2)+b,
              word+[K-1]+rng.choices(range(K-1),k=10)+word]
    rows,moves = [],[]
    decks = [rng.sample(range(N),N) for _ in range(2)]
    for seq,deck in zip(inputs,decks):
        seq += rng.choices(range(K),k=2)
        layout = deck.copy()
        row = []
        bits = 0
        for t,h in enumerate(seq):
            row.append(layout[h])
            layout = layout[-SHIFT:]+layout[:-SHIFT]
            if classes[h]:
                layout[K:] = reversed(layout[K:])
                bits |= 1<<t
        rows.append(tuple(row))
        moves.append(bits)
    assert sum((mask&((1<<(n-1))-1)).bit_count() for mask,n in zip(moves,WIDTHS))==7
    verdict,key = check(rows,moves,gap,groups(gap))
    assert verdict=="exact" and key and replay(rows,moves,groups(gap),key)
    return sha256(bytes(sum(decks,[])+classes)).hexdigest()


def scan(rows,gap,window):
    sparse.CAP = CAP
    old = [row[:n] for row,n in zip(rows,WIDTHS)]
    ties = groups(gap)
    times = [tuple(t for group in ties for p,t in group if p==panel) for panel in range(2)]
    old = [tuple(row) for row in old]
    required = [[((1<<b)-1)^((1<<a)-1) for a,b in item["intervals"]] for item in window]
    counts = {n:Counter() for n in (7,8)}
    wins = []
    for bits,n in sparse.schedules(old,ties):
        if n<7:
            continue
        counts[n]["base"] += 1
        if not all(all(mask&v for mask in masks) for v,masks in zip(bits,required)):
            continue
        counts[n]["windows"] += 1
        available = [original_domains(r,b&((1<<(len(r)-1))-1),t)
                     for r,b,t in zip(old,bits,times)]
        if not all(available):
            counts[n]["base_cards"] += 1
            continue
        w,e = available
        if any(not (w[j]&w[j+1]&e[j]&e[j+1]) for j in range(0,48,2)):
            counts[n]["base_heads"] += 1
            continue
        for extended in tail_bits(bits):
            verdict,key = check(rows,extended,gap,ties)
            counts[n][verdict] += 1
            if key:
                counts[n]["physical"] += 1
                wins.append(dict(bits=extended,count=n,key=key,
                                 key_hash=sha256(bytes(sum(key[0],[])+key[1])).hexdigest()))
    return dict(counts=counts,wins=wins)


def forward(row,key,classes):
    deck = key.copy()
    for i,eye in enumerate(row):
        head = deck.index(eye)
        if head>=K:
            return i
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if classes[head]:
            deck[K:] = deck[K:][::-1]
    return len(row)


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    windows = HERE/"rotation_result.json"
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    tails = [tuple(raw["W1"][40:]),tuple(raw["E2"][45:])]
    rows = [r[:n+2] for r,n in zip(tails,WIDTHS)]
    interval = json.loads(windows.read_bytes())["local"]
    paths = (source,windows,HERE/"sparse.py",HERE/"DENSE_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    results = {}
    for gap in (11,12):
        digest = plant(gap)
        case = scan(rows,gap,interval)
        for win in case["wins"]:
            resets,classes = win["key"]
            win["frozen_lengths"] = [forward(row,key,classes) for row,key in zip(tails,resets)]
        results[gap] = dict(plant_hash=digest,case=case)
        print(gap,case["counts"],flush=True)
        (HERE/"dense_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                        indent=2)+"\n")
