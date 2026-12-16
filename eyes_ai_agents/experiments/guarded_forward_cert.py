"""Forward provenance of each card, with an explicit Hall certificate for each excluded branch."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from crib_seed_unknown_classes import rows_for

HERE = Path(__file__).resolve().parent
SEED = '1602763862'
N = 83


def domains(rows, known, tags, moves):
    # At every current position, carry the bitset of possible original positions.
    initial = np.zeros((N, 2), dtype=np.uint64)
    for j in range(N):
        initial[j, j//64] = 1 << (j%64)
    common = np.full((N, 2), np.iinfo(np.uint64).max, dtype=np.uint64)
    for name, row in rows.items():
        state = np.broadcast_to(initial, (N,N,2)).copy()
        for t, card in enumerate(row):
            choices = (known[name,t],) if (name,t) in known else (0,1)
            branches = []
            for k in choices:
                moved = state[:, moves[k]].copy()
                moved[card, tags[moves[k]] != k+1] = 0
                branches.append(moved)
            state = branches[0] if len(branches)==1 else branches[0] | branches[1]
        common &= np.bitwise_or.reduce(state, axis=1)
    return np.array([[(int(bits[j//64]) >> (j%64)) & 1 for j in range(N)] for bits in common], dtype=bool)


def deficient_set(matrix):
    match = maximum_bipartite_matching(csr_matrix(matrix), perm_type='column')
    cards = set(np.flatnonzero(match < 0).tolist())
    if not cards:
        return None
    while True:
        slots = np.flatnonzero(matrix[sorted(cards)].any(axis=0)).tolist()
        more = set(np.flatnonzero(np.isin(match, slots)).tolist())
        if more <= cards:
            assert len(slots) < len(cards)
            return dict(cards=sorted(cards), slots=slots)
        cards |= more


def main():
    corpus = HERE.parent/'data/corpus.json'
    names = ['guarded_card_hall','guarded_decoder_cuts','guarded_decoder_single_bits']
    files = [HERE/(name+'.json') for name in names]
    layout, fits, singles = [json.loads(p.read_bytes())['results'][SEED] for p in files]
    rows = json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values())) == 1036
    tags = np.array(layout['fit']['tags'])
    base = np.array(rows_for(int(SEED))[0])
    moves = [base, np.where(base<16,(base+1)%16,base)]
    root = np.argsort(fits[-1]['witness']['slots'])
    known = {}
    for name,row in rows.items():
        deck = root.copy()
        for t,c in enumerate(row[:12]):
            k = int(tags[np.flatnonzero(deck==c)[0]])-1
            assert k in (0,1)
            known[name,t] = k
            deck = deck[moves[k]]
    prefix = {name:[known[name,t] for t in range(12)] for name in rows}
    trace = []
    for r in singles['rounds'][:2]:
        assert deficient_set(domains(rows,known,tags,moves)) is None
        added = {}
        for v in r['forbidden']:
            t, group, k = v['raw'], v['panels'], v['forbidden']
            first = group[0]
            assert all(prefix[n][0]==prefix[first][0] and rows[n][1:t+1]==rows[first][1:t+1] for n in group)
            trial = dict(known)
            for n in group:
                trial[n,t] = k
                added[n,t] = 1-k
            cert = deficient_set(domains(rows,trial,tags,moves))
            assert cert
            trace.append(dict(raw=t,panels=group,forbidden=k,certificate=cert))
        known.update(added)
    final = deficient_set(domains(rows,known,tags,moves))
    assert final
    rng = random.Random(1647)
    plant = {}
    partial = {}
    for n,row in rows.items():
        deck = root.copy()
        plant[n] = []
        for t in range(len(row)):
            head = rng.choice(np.flatnonzero(tags))
            k = int(tags[head])-1
            plant[n].append(int(deck[head]))
            if (n,t) in known:
                partial[n,t] = k
            deck = deck[moves[k]]
    legal = domains(plant, partial, tags, moves)
    assert legal[root,np.arange(N)].all()
    key = hashlib.sha256(bytes(root.tolist()+tags.tolist()+base.tolist())).hexdigest()
    paths = [corpus,*files,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    out = dict(seed=SEED, raw0_12=prefix, forced=trace, final=final, plant_key_hash=key,
               coords='zero-based raw, header included, full nine panels previously exposed',
               hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(len(trace),final)


if __name__ == '__main__':
    main()
