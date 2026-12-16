"""Exact ten-read, free-interleave feasibility with an arbitrary local deck."""
import hashlib
import itertools
import json
import random
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tokens(cards):
    # cards[0] is the observed preceding top. Every subsequent first appearance
    # of a lower card can initially be assigned any still-unused slot.
    pos = {}
    next_id = 0
    result = []
    for top, read in zip(cards, cards[1:]):
        assert top != read
        if read not in pos:
            pos[read] = next_id
            next_id += 1
        slot = pos.pop(read)
        pos[top] = slot
        result.append(slot)
    return tuple(result)


@lru_cache(maxsize=64)
def masks(n, k, length, origin):
    levels = destinations(n, length)
    return [[sum(1 << i for i, x in enumerate(perm) if (x-origin) % n < k) for perm in level]
            for level in levels]


def match(domains):
    owner = {}

    def assign(token, seen):
        options = domains[token]
        while options:
            bit = options & -options
            options ^= bit
            if bit in seen:
                continue
            seen.add(bit)
            if bit not in owner or assign(owner[bit], seen):
                owner[bit] = token
                return True
        return False

    return all(assign(t, set()) for t in sorted(domains, key=lambda t: domains[t].bit_count()))


@lru_cache(maxsize=4)
def destinations(n, length):
    levels = [[tuple(range(n))]]
    for _ in range(length - 1):
        levels.append([tuple(2 * (x % (n // 2)) + ((x // (n // 2)) ^ b)
                             for x in perm) for perm in levels[-1] for b in (0, 1)])
    return levels


def fixed_match(trace, n, word, domains):
    order = sorted(domains, key=lambda q: domains[q].bit_count())
    levels = destinations(n, len(trace))
    choices = {}
    for q in order:
        choices[q] = []
        bits = domains[q]
        while bits:
            slot = bits & -bits
            bits ^= slot
            zeros = ones = 0
            for t, token in enumerate(trace[:-1]):
                if token == q:
                    depth_word = word >> (len(trace)-1-t)
                    head = levels[t][depth_word][slot.bit_length()-1]
                    if (word >> (len(trace)-2-t)) & 1:
                        ones |= 1 << head
                    else:
                        zeros |= 1 << head
            if not zeros & ones:
                choices[q].append((slot, zeros, ones))

    def visit(j, used, zeros, ones):
        if j == len(order):
            return True
        return any(visit(j+1, used | s, zeros | z, ones | o)
                   for s, z, o in choices[order[j]] if not (used & s or zeros & o or ones & z))

    return visit(0, 0, 0, 0)


def possible(trace, n, k, fixed=False, origin=0):
    allowed = masks(n, k, len(trace), origin)

    def visit(t, word, domains):
        q = trace[t]
        choices = allowed[t][word] & domains.get(q, (1 << n) - 1)
        if not choices:
            return False
        new = {**domains, q: choices}
        if t + 1 == len(trace):
            return match(new) and (not fixed or fixed_match(trace, n, word, new))
        return any(visit(t + 1, 2 * word + b, new) for b in (0, 1))

    return visit(0, 0, {})


def physical(deck, h, b):
    deck = list(deck)
    deck[0], deck[h + 1] = deck[h + 1], deck[0]
    half = (len(deck) - 1) // 2
    packets = deck[1:1 + half], deck[1 + half:]
    return [deck[0], *itertools.chain.from_iterable(zip(packets[b], packets[1-b]))]


def calibrate():
    # All equality patterns by card renaming permit the identity initial deck.
    for k in range(1, 5):
        states = [(list(range(5)), (0,))]
        for _ in range(4):
            states = [(after, reads + (after[0],)) for deck, reads in states
                      for h in range(k) for b in (0, 1) for after in [physical(deck, h, b)]]
        oracle = {tokens(cards) for _, cards in states}
        fixed_oracle = set()
        for classes in itertools.product(range(2), repeat=k):
            for heads in itertools.product(range(k), repeat=4):
                deck = list(range(5))
                cards = [0]
                for h in heads:
                    deck = physical(deck, h, classes[h])
                    cards.append(deck[0])
                fixed_oracle.add(tokens(cards))
        for rest in itertools.product(range(5), repeat=4):
            cards = (0,) + rest
            if all(a != b for a, b in zip(cards, cards[1:])):
                trace = tokens(cards)
                assert possible(trace, 4, k) == (trace in oracle)
                assert possible(trace, 4, k, True) == (trace in fixed_oracle)
    rng = random.Random(1365)
    for _ in range(100):
        deck = rng.sample(range(83), 83)
        k = rng.randint(1, 60)
        classes = rng.choices(range(2), k=k)
        cards = [deck[0]]
        for _ in range(10):
            h = rng.randrange(k)
            deck = physical(deck, h, classes[h])
            cards.append(deck[0])
        assert possible(tokens(cards), 82, k)
        assert possible(tokens(cards), 82, k, True)


@lru_cache(None)
def width(trace, fixed, origin=0):
    low, high = 0, 82
    while high - low > 1:
        mid = (low + high) // 2
        if possible(trace, 82, mid, fixed, origin):
            high = mid
        else:
            low = mid
    return high


def scan(panels, fixed):
    return {name: [width(tokens(cards[i-1:i+10]), fixed) for i in range(2, len(cards)-9)]
            for name, cards in panels.items()}


if __name__ == '__main__':
    calibrate()
    path = ROOT / 'data/corpus.json'
    panels = json.loads(path.read_text())['full']
    rng = random.Random(1365)
    renamings = {p: rng.sample(range(83), 83) for p in panels}
    reports = {}
    for fixed in [False, True]:
        widths = scan(panels, fixed)
        assert widths == scan({p: [renamings[p][x] for x in row] for p, row in panels.items()}, fixed)
        histogram = Counter(k for row in widths.values() for k in row)
        maximum = max(histogram)
        reports['fixed' if fixed else 'free'] = dict(histogram=dict(sorted(histogram.items())),
            max_examples=[(p,i) for p,row in widths.items() for i,k in enumerate(row,2) if k==maximum])
    trace_count = width.cache_info().currsize // 2
    for size in range(1, 11):
        shortest = [(p, i, row[i-1:i+size]) for p,row in panels.items()
                    for i in range(2, len(row)-size+1)
                    if width(tokens(row[i-1:i+size]), True) >= maximum]
        if shortest:
            break
    motifs = {tokens(cards) for _, _, cards in shortest}
    assert len(motifs) == 1
    motif = motifs.pop()
    shifted = [width(motif, True, origin) for origin in range(82)]
    print(json.dumps(dict(corpus_sha256=sha(path), code_sha256=sha(Path(__file__)),
                          coordinates='raw zero-based; ten reads starting at i>=2; predecessor known',
                          results=reports, distinct_traces=trace_count,
                          shortest_fixed_obstructions_including_prior_top=shortest,
                          motif_widths_by_cyclic_origin=shifted,
                          calibration='all 4-lower-slot four-read patterns K=1..4; 100 physical plants; panel relabel control')))
