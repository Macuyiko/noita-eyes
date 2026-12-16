from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
MASK = (1 << N) - 1


@lru_cache(maxsize=32768)
def previous(domain, k, shift):
    if domain in (0,MASK):
        return domain
    reserve = domain >> k
    reversed_reserve = int(f"{reserve:0{N-k}b}"[::-1], 2) << k
    union = domain | reversed_reserve
    return ((union >> shift) | (union << (N-shift))) & MASK


def domains(row, card, k, shift):
    live = (1 << k) - 1
    domain = MASK
    for eye in reversed(row):
        domain = previous(domain, k, shift)
        if eye == card:
            domain &= live
        if not domain:
            break
    return domain


def matching(domains_by_card):
    owners = {}
    free = MASK

    def assign(card, seen):
        nonlocal free
        remaining = domains_by_card[card]
        available = remaining & free
        if available:
            slot = available & -available
            owners[slot] = card
            free ^= slot
            return True
        while remaining:
            slot = remaining & -remaining
            remaining ^= slot
            if slot in seen:
                continue
            seen.add(slot)
            if assign(owners[slot], seen):
                owners[slot] = card
                return True
        return False

    return all(assign(card, set())
               for card in sorted(range(N), key=lambda c: domains_by_card[c].bit_count()))


def screen(rows):
    repeats = set()
    for row in rows:
        for card in set(row):
            indices = [i for i, eye in enumerate(row) if eye == card]
            for i, j in zip(indices, indices[1:]):
                repeats.add(j-i)
    counts = Counter()
    survivors = []
    for k in range(1, 42):
        for shift in range(k, N-k+1):
            counts["tested"] += 1
            if any(not domains([0]+[1]*(gap-1)+[0], 0, k, shift)
                   for gap in sorted(repeats)):
                continue
            counts["consecutive_repeat_gaps"] += 1
            shared = [MASK]*N
            for row in rows:
                local = [domains(row, card, k, shift) for card in range(N)]
                if not all(local) or not matching(local):
                    break
                shared = [a & b for a, b in zip(shared, local)]
            else:
                counts["independent_reset"] += 1
                if all(shared) and matching(shared):
                    counts["common_reset"] += 1
                    survivors.append((k,shift))
    return dict(counts), survivors


def check_plants():
    rng = Random(553)
    for k, shift in [(2,2),(7,35),(25,29),(40,42),(41,41)]:
        reset = rng.sample(range(N), N)
        shared = [MASK]*N
        for _ in range(3):
            deck = reset.copy()
            row = []
            for _ in range(100):
                head = rng.randrange(k)
                row.append(deck[head])
                deck = deck[-shift:] + deck[:-shift]
                if head % 2:
                    deck[k:] = reversed(deck[k:])
            local = [domains(row,card,k,shift) for card in range(N)]
            assert all(local[card] & (1 << i) for i,card in enumerate(reset))
            shared = [a & b for a,b in zip(shared,local)]
        assert matching(shared)


if __name__ == "__main__":
    check_plants()
    source = ROOT/"data/corpus.json"
    rows = list(json.loads(source.read_bytes())["full"].values())
    assert sum(map(len, rows)) == 1036
    results = {}
    for first in (0,1):
        framed = [row[first:] for row in rows]
        result = screen(framed)
        control = screen([[(17*x+5)%N for x in row] for row in framed])
        assert control == result
        results[first] = result
        print(first, result[0], flush=True)
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
              for p in (source, HERE/"PLAN.md", Path(__file__))}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
