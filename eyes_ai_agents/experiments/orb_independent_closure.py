"""Joint fixed-head closure with independent decks at entry to each crib."""
from pathlib import Path
from itertools import combinations
import csv
import hashlib
import json
import random
import re
from stutter_source_closure import closure

HERE = Path(__file__).resolve().parent

def compatible(words, rows, group):
    # Each node is one observed card's physical position at one panel/time.
    parent, edges, labels, times = [], [], [], []
    def node(time):
        i = len(parent)
        parent.append(i)
        edges.append({})
        labels.append(None)
        times.append({time})
        return i

    pending = []
    heads = {}
    for panel, (word, row) in enumerate(zip(words, rows)):
        cards = sorted(set(row))
        previous = {}
        for t, (letter, card) in enumerate(zip(word, row)):
            current = {c: node((panel, t)) for c in cards}
            if t:
                g = group.get(word[t-1], word[t-1])
                for c in cards:
                    edges[previous[c]][(g, 1)] = current[c]
                    edges[current[c]][(g, -1)] = previous[c]
            q = current[card]
            labels[q] = letter
            if letter in heads:
                pending.append((q, heads[letter]))
            heads[letter] = q
            previous = current

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    while pending:
        a, b = map(root, pending.pop())
        if a == b:
            continue
        if times[a] & times[b] or (labels[a] and labels[b] and labels[a] != labels[b]):
            return False
        if len(times[a]) < len(times[b]):
            a, b = b, a
        parent[b] = a
        times[a].update(times[b])
        labels[a] = labels[a] or labels[b]
        for g, dest in edges[b].items():
            if g in edges[a]:
                pending.append((edges[a][g], dest))
            else:
                edges[a][g] = dest
    return True

def main():
    loc = HERE/'book_source/resources/common.csv'
    corpus = HERE.parent/'data/corpus.json'
    with loc.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        en = next(reader).index('en')
        texts = {r[0]:r[en] for r in reader if len(r)>en}
    words = [re.sub('[^a-z]+',' ',texts['itempickupdesc_orb_'+k].replace(r'\n',' ').lower()).strip()[o:o+25] for k,o in [('04',6),('13',12)]]
    data = json.loads(corpus.read_bytes())['full']
    assert sum(map(len,data.values())) == 1036
    rows = [data[k][25:50] for k in ('E1','W1')]
    rng = random.Random(1670)
    plants = []
    for trial in range(50):
        size = 17
        letters = 'abcdefgh'
        classes = {a: rng.randrange(3) for a in letters}
        moves = [rng.sample(range(size),size) for _ in range(3)]
        decks = [rng.sample(range(size),size) for _ in range(2)]
        plants.append([classes,moves,decks.copy()])
        pt = [''.join(rng.choices(letters,k=25)) for _ in decks]
        ct = []
        for deck,word in zip(decks,pt):
            out = []
            for a in word:
                out.append(deck[letters.index(a)])
                deck = [deck[j] for j in moves[classes[a]]]
            ct.append(out)
        assert compatible(pt,ct,classes)
    assert not compatible(['aba','aba'],[[1,2,1],[1,2,3]],{})
    alphabet = sorted(set(''.join(words)))
    records = []
    for pt in (words,words[::-1]):
        def test(group):
            return compatible(pt,rows,group)
        fails = [a+b for a,b in combinations(alphabet,2) if not test({b:a})]
        sync = [(25+i,25+i+n) for n in range(1,26) for i in range(26-n)
                if not closure([w[i:i+n] for w in pt],[r[i:i+n] for r in rows])]
        # Split one character at a time while the contradiction survives.
        group = {c:int(c in 'aeiou') for c in alphabet}
        for c in alphabet:
            trial = {a:g for a,g in group.items() if a != c}
            if not test(trial):
                group = trial
        core = [''.join(a for a in alphabet if group.get(a)==g) for g in (0,1)]
        assert not test(group)
        assert all(test({a:g for a,g in group.items() if a!=c}) for c in group)
        records.append(dict(split_minimal_core=core,words=pt,individual=test({}),single_merges_failed=fails,
                            vowel_other=test({c:int(c in 'aeiou') for c in alphabet}),
                            single_row=test(dict.fromkeys(alphabet,0)),shortest_sync=sync[0]))
    result = dict(records=records,alphabet=alphabet,plant_seed=1670,plants_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
                  scope='Raw header-inclusive [25,50), previously exposed, independent entry decks; no key fitting or external evaluation.',
                  sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,loc,Path(__file__),HERE/'stutter_source_closure.py')})
    print(json.dumps(records))
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
if __name__ == '__main__':
    main()
