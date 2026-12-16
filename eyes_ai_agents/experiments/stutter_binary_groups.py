"""Search binary character groupings with a monotone private-deck closure test."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import hashlib
import json
import random

from orb_independent_closure import compatible

HERE = Path(__file__).resolve().parent
CAP = 600

def search(words, rows, cap=CAP, fixed=None):
    counts = Counter(''.join(words))
    group = dict(fixed or {})
    order = sorted(set(counts)-set(group), key=lambda a: (-counts[a],a))
    sizes = [sum(counts[a] for a,c in group.items() if c==j) for j in range(2)]
    nodes = 0

    def visit(i):
        nonlocal nodes
        if nodes == cap:
            return 'capped'
        nodes += 1
        if not compatible(words,rows,group):
            return 'impossible'
        if i == len(order):
            return group.copy()
        a = order[i]
        # Swapping class names gives the same model.
        for c in ([0] if i == 0 and not fixed else sorted(range(2),key=lambda j:(sizes[j],j))):
            group[a] = c
            sizes[c] += counts[a]
            result = visit(i+1)
            sizes[c] -= counts[a]
            del group[a]
            if result != 'impossible':
                return result
        return 'impossible'

    result = visit(0)
    return dict(result=result,nodes=nodes)

def work(case):
    return dict(case=case[0],**search(case[1],case[2]))

def main():
    source = HERE.parent/'data/corpus.json'
    prior = HERE/'stutter_fixed_continuations.json'
    paths = [source,prior,Path(__file__),HERE/'orb_independent_closure.py']
    data = json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows = [data[k][1:] for k in ('E1','W1')]
    cases = []
    rng = random.Random(1672)
    keys = []
    for i in range(8):
        letters = 'abcdefgh'
        words = [''.join(rng.choices(letters,k=len(row))) for row in rows]
        groups = {c:rng.randrange(2) for c in letters}
        moves = [rng.sample(range(83),83) for _ in range(2)]
        decks = [rng.sample(range(83),83) for _ in rows]
        keys.append([groups,moves,decks])
        cards = []
        for word,deck in zip(words,decks):
            output = []
            for c in word:
                output.append(deck[letters.index(c)])
                deck = [deck[j] for j in moves[groups[c]]]
            cards.append(output)
        assert compatible(words,cards,groups)
        cases.append(('plant'+str(i),words,cards))
    smallwords = ['abcabc','bacbca']
    for _ in range(20):
        smallrows = [rng.choices(range(5),k=6) for _ in smallwords]
        truth = any(compatible(smallwords,smallrows,dict(zip('abc',g))) for g in product(range(2),repeat=3))
        assert isinstance(search(smallwords,smallrows)['result'],dict)==truth
    for i,r in enumerate(json.loads(prior.read_bytes())['records']):
        if not r['full_checks'].get('individual'):
            continue
        path = HERE/'english_grimm_source'/('en_'+r['profile']+'.txt')
        text = path.read_text(encoding='utf-8').strip()
        paths.append(path)
        a,b = r['positions'][1::2]
        offsets = (b,a) if r['reverse'] else (a,b)
        words = [text[t-24:t-24+len(row)] for t,row in zip(offsets,rows)]
        cases.append((i,words,rows))
    with ProcessPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(work,cases))
    # Freeze ordering and assignment for letters absent from the fit without
    # looking at their ciphertext. The full source candidates are preselected.
    short = [(i,[w[:49] for w in words],[r[:49] for r in rows]) for i,words,rows in cases]
    with ProcessPoolExecutor(max_workers=8) as pool:
        forecasts = list(pool.map(work,short))
    for (i,words,rows),fit,out in zip(cases,forecasts,results):
        group = fit['result']
        fit['full_pass'] = None
        if isinstance(group,dict):
            extended = {c:group.get(c,0) for c in set(''.join(words))}
            fit['full_pass'] = compatible(words,rows,extended)
            fit['unseen'] = sorted(set(extended)-set(group))
            fit['free_unseen'] = search(words,rows,fixed=group)
        out['prefix_fit'] = fit
    for (i,w,r),out in zip(cases,results):
        if isinstance(out['result'],dict):
            assert compatible(w,r,out['result'])
        if isinstance(i,str):
            assert isinstance(out['result'],dict)
    result = dict(records=results,scope='Raw1:end of each E1/W1, N1671 fixed placements and independent entry decks, no held-out cells, class closure necessary only.',
                  cap=CAP,plant_keys_sha256=hashlib.sha256(json.dumps(keys).encode()).hexdigest(),
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
    print('prefix/full targets',Counter((isinstance(r['prefix_fit']['result'],dict),r['prefix_fit']['full_pass']) for r in results[8:]))
    print(Counter('pass' if isinstance(r['result'],dict) else r['result'] for r in results[8:]),sum(r['nodes'] for r in results[8:]))
if __name__=='__main__':
    main()
