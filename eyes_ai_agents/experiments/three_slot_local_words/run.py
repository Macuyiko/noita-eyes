"""Exact projected chart enumeration for six-cell ciphertext motifs with lag-two returns."""
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def pattern(seq):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in seq)


def words(n):
    if not n:
        yield ()
        return
    for prefix in words(n - 1):
        for x in range(max(prefix, default=-1) + 2):
            yield prefix + (x,)


def charts(k, prefix=(), external=0):
    # Private heads/tails are 2*u and 2*u+1. External slots are named by first use.
    if len(prefix) == k:
        yield prefix
        return
    u = len(prefix)
    for z in range(2*k + external + 1):
        ancestor = z // 2
        while ancestor < u:
            ancestor = prefix[ancestor] // 2
        if ancestor == u:
            continue
        yield from charts(k, prefix + (z,), external + (z == 2*k + external))


def encrypt(word, chart):
    cards = list(range(3*len(chart)))
    emitted = []
    for u in word:
        h, t, z = 2*u, 2*u+1, chart[u]
        emitted.append(cards[h])
        cards[t], cards[z], cards[h] = cards[h], cards[t], cards[z]
    return pattern(emitted)


def embeds_in_full(word, chart):
    # Slot 0 is spare. Further external slots use heads of fresh idle actors.
    k = len(chart)
    slots = [j+1 for j in range(2*k)] + [0] + [2*j+1 for j in range(k, 41)]
    full = [slots[z] for z in chart] + [0]*(41-k)
    deck = list(range(83))
    trace = []
    for u in word:
        cycle = [2*u+1, 2*u+2, full[u]]
        trace.append(deck[cycle[0]])
        before = deck.copy()
        for src, dst in zip(cycle, cycle[1:]+cycle[:1]):
            deck[dst] = before[src]
    return pattern(trace)


def has_support(word, target):
    for i, symbol in enumerate(target):
        prev = [j for j in range(i) if target[j] == symbol]
        if prev:
            left = prev[-1]
            if not {word[left], word[i]}.intersection(word[left+1:i]):
                return False
    return True


def solve(target):
    feasible = {}
    candidates = [w for w in words(len(target)) if has_support(w, target)]
    for w in candidates:
        for c in charts(max(w)+1):
            if encrypt(w,c) == target:
                assert embeds_in_full(w,c) == target
                feasible[''.join(map(str,w))] = c
                break
    return dict(endpoint_candidates=len(candidates), witnesses=feasible)


def main():
    path = ROOT/'data/corpus.json'
    rows = json.loads(path.read_bytes())['full']
    assert sum(map(len,rows.values())) == 1036
    cases = {}
    for name, row in rows.items():
        for i in range(3,len(row)-2):
            if row[i] != row[i+2]:
                continue
            for start in range(max(3,i-3), min(i,len(row)-6)+1):
                motif = pattern(row[start:start+6])
                cases.setdefault(motif,[]).append([name,start])
    results = {''.join(map(str,t)):dict(windows=v, **solve(t)) for t,v in cases.items()}
    # Independent physical small-chart generator in parent-before-child order,
    # including all words, and adjacent doubles as impossible ciphertext controls.
    count = 0
    for c in itertools.product(range(1),range(3),range(5)):
        deck_chart = tuple(6 if z == 0 else z-1 for z in c)
        for w in itertools.product(range(3),repeat=6):
            ct = embeds_in_full(w,deck_chart)
            assert ct == encrypt(w,deck_chart)
            key = ''.join(map(str,ct))
            if key in results:
                assert ''.join(map(str,pattern(w))) in results[key]['witnesses']
            count += 1
    assert not solve((0,0,1))['witnesses']
    output = dict(corpus_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  control_traces=count, coordinates='zero-based header-inclusive, six cells from each start', motifs=results)
    (HERE/'result.json').write_text(json.dumps(output,indent=2))
    print([(k,len(v['windows']),v['endpoint_candidates'],len(v['witnesses'])) for k,v in results.items()])


if __name__ == '__main__':
    main()
