"""Calibration of pairwise shuffle identification under single-panel necessary closure."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from allomorph_transcribing import passes

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'english_grimm_source/en_space.txt'
CORPUS = HERE.parent / 'data/corpus.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def evaluate(pts, cts, groups, correct):
    pairs = set(combinations(sorted(set(np.concatenate(pts).tolist())), 2))
    edges = set()
    rows = []
    for panel, (pt, ct) in enumerate(zip(pts, cts)):
        if not passes(pt, ct, pt, 83):
            assert not correct
            return dict(rejected_free_panel=panel, checkpoints=rows)
        assert not correct or passes(pt, ct, groups[pt], 83)
        seen = set(pt.tolist())
        for a,b in sorted(pairs - edges):
            if a in seen and b in seen and not passes(pt, ct, np.where(pt == b, a, pt), 83):
                assert not correct or groups[a] != groups[b]
                edges.add((a,b))
        if panel in (0,8):
            triangle = next(((a,b,c) for a,b,c in combinations(sorted(set(np.concatenate(pts).tolist())),3)
                             if {(a,b),(a,c),(b,c)} <= edges), None)
            rows.append(dict(panels=panel+1, edges=len(edges), triangle=triangle,
                             lower_bound=3 if triangle else 2 if edges else 1))
    # The outgoing operation of the last cell can be replaced by a private
    # permutation: it transports its deck to the next independent panel start.
    pt = np.concatenate(pts)
    ct = np.concatenate(cts)
    ends = np.cumsum([len(x) for x in pts])[:-1] - 1
    def joint(classes):
        cls = classes.copy()
        cls[ends] = len(groups) + np.arange(len(ends))
        return passes(pt, ct, cls, 83)
    assert not correct or joint(groups[pt])
    if not joint(pt):
        assert not correct
        return dict(checkpoints=rows, rejected_joint_free=True)
    for a,b in sorted(pairs - edges):
        if not joint(np.where(pt == b, a, pt)):
            assert not correct or groups[a] != groups[b]
            edges.add((a,b))
    # With a known three-class plant, failure of two-coloring is exact.
    color = {}
    bipartite = True
    for v in set(pt.tolist()):
        if v in color:
            continue
        color[v] = 0
        stack = [v]
        while stack:
            x = stack.pop()
            for a,b in edges:
                if x not in (a,b):
                    continue
                y = b if x == a else a
                if y not in color:
                    color[y] = 1 - color[x]
                    stack.append(y)
                elif color[y] == color[x]:
                    bipartite = False
    return dict(checkpoints=rows, joint_edges=sorted(edges),
                joint_lower_bound=3 if not bipartite else 2 if edges else 1)


def main():
    text = SOURCE.read_text(encoding='utf-8').strip()
    labels = sorted(set(text))
    ids = {x:i for i,x in enumerate(labels)}
    sizes = [len(v) for v in json.loads(CORPUS.read_bytes())['full'].values()]
    records = []
    for seed in range(172700,172708):
        rng = random.Random(seed)
        groups = [i % 3 for i in range(len(labels))]
        rng.shuffle(groups)
        deck = rng.sample(range(83),83)
        moves = [rng.sample(range(83),83) for _ in range(3)]
        starts = [rng.randrange(len(text)-n+1) for n in sizes]
        pts = [np.array([ids[x] for x in text[i:i+n]]) for i,n in zip(starts,sizes)]
        cts = []
        for pt in pts:
            state = deck.copy()
            ct = []
            for ch in pt:
                ct.append(state[ch])
                state = [state[i] for i in moves[groups[ch]]]
            cts.append(np.array(ct))
        groups_array = np.array(groups)
        records.append(dict(seed=seed, starts=starts,
                            key_sha256=digest(json.dumps([deck,moves,groups]).encode()),
                            true=evaluate(pts,cts,groups_array,True),
                            displaced=evaluate([np.roll(pt,len(pt)//2) for pt in pts],cts,groups_array,False)))
    out = dict(records=records, labels=labels, lengths=sizes,
               coordinates='Synthetic full panels [0,length), no external header. Corpus used only for lengths.',
               hashes={p.name:digest(p.read_bytes()) for p in (SOURCE,CORPUS,Path(__file__),HERE/'allomorph_transcribing.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))
    print([(r['true']['checkpoints'],r['displaced'].get('rejected_free_panel')) for r in records])


if __name__ == '__main__':
    main()

