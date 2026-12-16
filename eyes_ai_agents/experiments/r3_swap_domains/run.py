from pathlib import Path
from collections import Counter
import hashlib
import json
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import load_corpus

N = 83
ALL = (1 << N) - 1


def rotate(bits, stride):
    return ((bits << stride) & ALL) | (bits >> (N - stride))


def label_domains(rows, width, stride):
    read = (1 << width) - 1
    roots = [ALL] * N
    for row in rows:
        times = [[] for _ in range(N)]
        for t, label in enumerate(row):
            times[label].append(t)
        for label, ticks in enumerate(times):
            if not ticks:
                continue
            domain = read
            for t in range(ticks[-1]-1, -1, -1):
                if domain & 3:
                    domain |= 3
                domain = rotate(domain, stride)
                if row[t] == label:
                    domain &= read
            roots[label] &= domain
    return roots


def hall(domains):
    owner = [-1] * N
    for label in sorted(range(N), key=lambda a: domains[a].bit_count()):
        seen = 0

        def augment(a):
            nonlocal seen
            options = domains[a] & ~seen
            while options:
                bit = options & -options
                options ^= bit
                if seen & bit:
                    continue
                seen |= bit
                p = bit.bit_length()-1
                if owner[p] < 0 or augment(owner[p]):
                    owner[p] = a
                    return True
            return False

        if not augment(label):
            witness = sorted({label} | {owner[i] for i in range(N) if seen >> i & 1})
            union = 0
            for a in witness:
                union |= domains[a]
            assert union.bit_count() < len(witness)
            return witness
    return None


def plant(rng, sizes, width, stride):
    deck = rng.sample(range(N), N)
    rows = []
    for size in sizes:
        cards = deck.copy()
        word = []
        for _ in range(size):
            head = rng.randrange(width)
            word.append(cards[head])
            cards = cards[stride:] + cards[:stride]
            if head == 0:
                cards[0], cards[1] = cards[1], cards[0]
        rows.append(word)
    return deck, rows


def run():
    corpus = load_corpus()
    rows = [r[1:] for r in corpus.values()]
    rng = random.Random(1052)
    result = {}
    for width in (27, 37):
        for stride in range(width, N-width+1):
            deck, positive = plant(rng, list(map(len,rows)), width, stride)
            planted = label_domains(positive, width, stride)
            assert all(planted[label] >> i & 1 for i,label in enumerate(deck))
            dom = label_domains(rows,width,stride)
            result[f'{width}/{stride}'] = dict(empty=[a for a,d in enumerate(dom) if not d],
                       support=[d.bit_count() for d in dom], hall=hall(dom),
                       control_key=hashlib.sha256(bytes(deck)).hexdigest(),
                       control_input=hashlib.sha256(bytes(sum(positive,[]))).hexdigest())
    for w in (27,37):
        rs=[(k,v) for k,v in result.items() if k.startswith(f'{w}/')]
        print(w,len(rs),sum(v['hall'] is not None for _,v in rs),[k for k,v in rs if v['hall'] is None])
    (HERE/'domains.json').write_text(json.dumps(result,indent=2))


if __name__ == '__main__':
    run()
