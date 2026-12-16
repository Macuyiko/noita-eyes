"""Conditional fork-pattern calibration from a shared entry deck at each fork."""
from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
from random import Random

here = Path(__file__).resolve().parent
sources = [here / 'english_grimm_source/en_space.txt',
           here / 'lumikki_rank_source/fi_space.normalized.txt']
corpus = here.parent / 'data/corpus.json'
full = json.loads(corpus.read_bytes())['full']
forks = [('E1', 'W1', 25, 50), ('E4', 'E5', 21, 43)]
heads = list(range(1, 74, 2))
base = [(i + 1) % 83 for i in range(83)]
root = bytes(range(83))  # label -> slot; common relabeling preserves equality


def edits(text, rng, mask):
    def excerpt(n):
        i = rng.randrange(len(text) // 2, len(text) - n + 1)
        return text[i:i+n]
    original = excerpt(len(mask))
    changed = list(original)
    for different, group in groupby(range(len(mask)), key=mask.__getitem__):
        cells = list(group)
        if different:
            while True:
                fragment = excerpt(len(cells))
                if all(original[i] != ch for i, ch in zip(cells, fragment)):
                    break
            changed[cells[0]:cells[-1]+1] = fragment
    return original, ''.join(changed)


def encrypt(text, slots, tables, verify):
    deck = root
    output = []
    states = []
    for ch in text:
        h = slots[ch]
        output.append(deck.index(h))
        deck = deck.translate(tables[int(ch in 'aeiouyäö')])
        states.append(deck)
    if verify:
        inverse = {v:k for k,v in slots.items()}
        state = root
        decoded = []
        for label in output:
            ch = inverse[state[label]]
            decoded.append(ch)
            state = state.translate(tables[int(ch in 'aeiouyäö')])
        assert ''.join(decoded) == text
    return output, states


masks = [[full[a][i] != full[b][i] for i in range(lo, hi)] for a,b,lo,hi in forks]
results = {}
for lang, source in enumerate(sources):
    text = source.read_text(encoding='utf8')
    counts = {}
    for k in range(32):
        rng = Random(1926000 + 100*k + lang)
        letters = sorted(set(text))
        slots = dict(zip(letters, rng.sample(heads,len(letters))))
        order = rng.sample(heads,len(heads))
        rows = {}
        for pairs in (1, 8):
            row = base.copy()
            for i,j in zip(order[:2*pairs:2],order[1:2*pairs:2]):
                row[i],row[j] = row[j],row[i]
            rows[str(pairs)] = row
        row = [-1]*83
        reserve = sorted(set(root)-set(heads))
        for i,j in zip(heads,rng.sample(reserve,len(heads))):
            row[i] = j
        unused = sorted(set(root)-set(row))
        for i,j in zip(reserve,rng.sample(unused,len(unused))):
            row[i] = j
        rows['independent'] = row
        for pair in range(32):
            samples = [edits(text,rng,m) for m in masks]
            for name,row in rows.items():
                assert sorted(row)==list(root) and all(v[h] not in heads for h in heads for v in (row,base))
                tables = [bytes(v + list(range(83,256))) for v in (base,row)]
                c = counts.setdefault(name,Counter())
                success = []
                for f,((a,b),m) in enumerate(zip(samples,masks)):
                    x,s = encrypt(a,slots,tables,pair==0)
                    y,t = encrypt(b,slots,tables,pair==0)
                    match = [u!=v for u,v in zip(x,y)] == m
                    success.append(match)
                    c[f'fork{f}'] += match
                    if f==0 and match:
                        c['tail_distinct_decks'] += s[11]!=t[11]  # after raw36
                c['both'] += all(success)
    results[source.name] = counts
print(json.dumps(dict(trials_per_language=1024, key_seeds='1926000+100*k+language_index',
    coordinates=forks,inputs={p.name:sha256(p.read_bytes()).hexdigest() for p in [*sources,corpus,Path(__file__)]},
    results=results),indent=2))
