"""All cyclic contiguous read windows, shared arbitrary post-raw1 deck."""
import hashlib
import json
from pathlib import Path
import random
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from clock_width import ROOT, primitive_words, schedule_costs, width
from local_width import physical, sha


def token_events(panels, n):
    top = panels[0][0]
    labels = [i for i in range(n+1) if i != top]
    events = [set() for _ in range(max(map(len, panels))-1)]
    for row in panels:
        assert row[0] == top
        pos = {c:i for i,c in enumerate(labels)}
        for t,(a,b) in enumerate(zip(row,row[1:])):
            token = pos.pop(b)
            pos[a] = token
            events[t].add(token)
    return labels, [sorted(e) for e in events]


def profile(events, n, word):
    offsets = np.arange(n)[:,None]
    ranks = ((np.arange(n)-offsets)%n+1).astype(np.uint8)
    # token x initial slot x window origin
    cost = np.zeros((n,n,n),np.uint8)
    perm = np.arange(n)
    for t, tokens in enumerate(events):
        bounds = ranks[:,perm].T.copy(order='C')
        for q in tokens:
            np.maximum(cost[q],bounds,out=cost[q])
        perm = 2*(perm%(n//2)) + ((perm//(n//2))^word[t%len(word)])
    return cost.transpose(2,0,1)


def solve(panels, words, keep_key=False):
    labels, events = token_events(panels,82)
    best = 83
    winner = None
    for word in words:
        costs = profile(events,82,word)
        lbs = np.maximum(costs.min(axis=1).max(axis=1),costs.min(axis=2).max(axis=1))
        for origin in np.argsort(lbs,kind='stable'):
            if lbs[origin] >= best:
                break
            m = costs[origin]
            width_here = width(m)
            if width_here >= best:
                continue
            best = width_here
            assignment = maximum_bipartite_matching(csr_matrix(m<=best),perm_type='column')
            deck = [panels[0][0]]+[None]*82
            for c,s in zip(labels,assignment):
                deck[int(s)+1] = c
            for row in panels:
                state = deck.copy()
                for t,c in enumerate(row[1:]):
                    h = state.index(c)-1
                    assert h>=0 and (h-origin)%82 < best
                    state = physical(state,h,word[t%len(word)])
                    assert state[0]==c
            winner = dict(width=best,origin=int(origin),word=''.join(map(str,word)),
                          deck_sha256=hashlib.sha256(bytes(deck)).hexdigest())
            if keep_key:
                winner['initial_deck_after_raw1'] = deck
    return winner


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    panels=[p[1:] for p in json.loads(path.read_text())['full'].values()]
    labels,events=token_events(panels,82)
    for word in [(0,), (1,0,1)]:
        assert np.array_equal(profile(events,82,word)[0],np.maximum.reduce(schedule_costs(panels,word,82)))
    rng=random.Random(1366)
    control=[]
    for row in panels:
        order=dict(zip(labels,rng.sample(labels,len(labels))))
        order[66]=66
        control.append([order[c] for c in row])
    words=primitive_words(8)
    print(json.dumps(dict(actual=solve(panels,words,True),control=solve(control,words),
        corpus_sha256=sha(path), code_sha256=sha(Path(__file__)),
        dependencies={f:sha(Path(__file__).with_name(f)) for f in ['clock_width.py','local_width.py']},
        coordinates='all raw [2,end), post-raw1 initial deck with known top 66; zero-based cyclic lower slots',
        configs=len(words)*82)))
