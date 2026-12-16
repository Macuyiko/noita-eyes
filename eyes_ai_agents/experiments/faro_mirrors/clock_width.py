"""Exact bottleneck read-window fitting for a periodic interleave clock."""
import itertools
import json
import hashlib
from pathlib import Path
import random
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from local_width import physical, sha

ROOT = Path(__file__).resolve().parents[2]


def schedule_costs(panels, word, n):
    # Entry is the state after the first body card has been emitted.
    top = panels[0][0]
    labels = [x for x in range(n+1) if x != top]
    states = []
    result = []
    for cards in panels:
        assert cards[0] == top
        tokens = {label: i for i,label in enumerate(labels)}
        reads = []
        for before, after in zip(cards, cards[1:]):
            token = tokens.pop(after)
            reads.append(token)
            tokens[before] = token
        states.append(reads)
        result.append(np.zeros((n,n), dtype=np.uint8))
    perm = np.arange(n)
    for t in range(max(map(len,states))):
        for row, costs in zip(states, result):
            if t < len(row):
                q = row[t]
                np.maximum(costs[q], perm+1, out=costs[q], casting='unsafe')
        perm = 2*(perm % (n//2)) + ((perm//(n//2)) ^ word[t % len(word)])
    return result


def width(cost):
    # Assignment rows are original card labels; columns are initial lower slots.
    low, high = int(cost.min(axis=1).max())-1, len(cost)
    while high-low > 1:
        k = (low+high)//2
        matching = maximum_bipartite_matching(csr_matrix(cost <= k), perm_type='column')
        if np.all(matching >= 0):
            high = k
        else:
            low = k
    return high


def primitive_words(limit):
    return [w for k in range(1,limit+1) for w in itertools.product(range(2),repeat=k)
            if all(w != w[:d]*(k//d) for d in range(1,k) if k%d == 0)]


def check():
    rng = random.Random(1366)
    for _ in range(20):
        n = 6
        initial = rng.sample(range(n+1), n+1)
        k = rng.randint(1,n)
        word = rng.choice(primitive_words(4))
        panels = []
        for _ in range(3):
            deck = initial.copy()
            cards = [deck[0]]
            for t in range(20):
                deck = physical(deck, rng.randrange(k), word[t%len(word)])
                cards.append(deck[0])
            panels.append(cards)
        cost = np.maximum.reduce(schedule_costs(panels,word,n))
        exact = width(cost)
        assert exact <= k
        # Direct physical decoding of all 720 possible starts.
        best = n
        for lower in itertools.permutations(initial[1:]):
            used = 0
            for row in panels:
                deck = [initial[0],*lower]
                for t,c in enumerate(row[1:]):
                    h = deck.index(c)-1
                    used = max(used,h+1)
                    if used >= best:
                        break
                    deck = physical(deck,h,word[t%len(word)])
                if used >= best:
                    break
            best = min(best,used)
        assert exact == best


def score(panels, words):
    rows = []
    for w in words:
        m = schedule_costs(panels,w,82)
        private = [width(c) for c in m]
        rows.append(dict(word=''.join(map(str,w)), private=private, all_private=max(private),
                         train=width(np.maximum.reduce(m[:3])), reserve=width(np.maximum.reduce(m[3:])),
                         all_shared=width(np.maximum.reduce(m))))
    return rows


def report(rows):
    pick = min(rows,key=lambda r:(r['train'],len(r['word']),r['word']))
    return dict(word_count=len(rows), training_pick=pick, minimums={
        field:min(rows,key=lambda r:(r[field],len(r['word']),r['word'])) for field in ['all_private','all_shared']},
        panel_minimums=[min(r['private'][i] for r in rows) for i in range(9)])


if __name__ == '__main__':
    check()
    path = ROOT/'data/corpus.json'
    data = json.loads(path.read_text())['full']
    names = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    panels = [data[p][1:] for p in names]
    rng = random.Random(1366)
    labels = [c for c in range(83) if c!=66]
    controls = []
    for row in panels:
        mapping = dict(zip(labels,rng.sample(labels,len(labels))))
        mapping[66] = 66
        controls.append([mapping[x] for x in row])
    words = primitive_words(8)
    actual = score(panels,words)
    control = score(controls,words)
    assert all(a['private']==b['private'] for a,b in zip(actual,control))
    print(json.dumps(dict(corpus_sha256=sha(path),code_sha256=sha(Path(__file__)),
        helper_sha256=sha(Path(__file__).with_name('local_width.py')),coordinate='raw1 top, read raw2..end, word[0] after raw2',
        names=names, actual=report(actual), panel_relabel=report(control),
        rows_sha256=hashlib.sha256(json.dumps(actual).encode()).hexdigest())))
