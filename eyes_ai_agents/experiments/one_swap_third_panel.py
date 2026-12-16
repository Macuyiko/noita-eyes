"""Add the third panel to all N1612 one-transposition candidates."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import random

from overlap_shared_entry_orbits import relations, conflict

HERE = Path(__file__).resolve().parent


def rename(row, swap):
    a,b = swap
    return [b if x==a else a if x==b else x for x in row]


def square_clash(edges):
    # Combine two observed translations in either order. The result is a
    # partial function of the source and the *sum* of the translations.
    adj = defaultdict(list)
    for x,y,d,_ in edges:
        adj[x].append((y,d))
        adj[y].append((x,tuple(-v for v in d)))
    for x, neighbors in adj.items():
        dest = {}
        for m,d in neighbors:
            for y,e in adj[m]:
                key = (tuple(a+b for a,b in zip(d,e)),y[0])
                if dest.setdefault(key,y)!=y:
                    return True
    return False


def accepts(rows, edits, shared):
    edges = relations(rows, edits, shared)
    return not square_clash(edges) and conflict(edges) is None


def plant(seed,mode):
    rng = random.Random(seed)
    template = rng.choices(range(26),k=45)
    edits = [(rng.randrange(8,27),0),(rng.randrange(37,42),2)]
    keys = rng.sample(range(83),83)
    swap = rng.sample(keys,2)
    moves = [rng.randrange(83) for _ in range(29)]
    decks = [keys.copy() for _ in range(3)]
    decks[1] = rename(keys,swap)
    if mode=='W4':
        decks[0] = decks[1]
    elif mode=='private':
        decks[0] = rng.sample(keys,83)
    rows = []
    for p,deck in enumerate(decks):
        word = template.copy()
        for i,panel in edits:
            if p==panel:
                word[i]=26+p
        if p==1:
            word.insert(8,27)
        offset = rng.randrange(83)
        row=[]
        for h in word:
            row.append(deck[(h-offset)%83])
            offset+=moves[h]
        rows.append(row)
    assert test(rows,edits,swap,mode)
    return hashlib.sha256(json.dumps([decks,moves,rows]).encode()).hexdigest()


def test(rows,edits,swap,mode):
    corrected=[rename(rows[0],swap) if mode=='W4' else rows[0],rename(rows[1],swap),rows[2]]
    return accepts(corrected,edits,(1,2) if mode=='private' else (0,1,2))


def main():
    source = HERE.parent/'data/corpus.json'
    shapes = HERE/'triple_branch_gap.json'
    prior = HERE/'one_swap_square.json'
    full = json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    rows=[full[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    cases=next(r['solutions'] for r in json.loads(shapes.read_bytes())['results'] if r['w4_omitted']==67)
    swaps=json.loads(prior.read_bytes())['orbit_survivors']
    modes=['private','E5','W4']
    controls=[plant(s,m) for m in modes for s in range(8)]
    accepted=[]
    counts=Counter()
    for case in cases:
        edits=[tuple(v) for v in case]
        later=next(i for i,p in edits if p==2)
        for swap in swaps[str(later)]:
            counts[later]+=1
            if not test(rows,edits,swap,'private'):
                continue
            fits=['private']+[m for m in modes[1:] if test(rows,edits,swap,m)]
            accepted.append(dict(edits=case,swap=swap,passes=fits))
    print(counts,Counter(m for r in accepted for m in r['passes']))
    certificates = {}
    for mode in modes[1:]:
        corrected=[rename(rows[0],(8,21)) if mode=="W4" else rows[0],rename(rows[1],(8,21)),rows[2]]
        edges=relations(corrected,[(10,0),(38,2)],(0,1,2))
        for edge in edges.copy():
            reduced=edges.copy()
            reduced.remove(edge)
            if conflict(reduced):
                edges=reduced
        certificates[mode]=dict(edges=edges,clash=conflict(edges))
    files=[source,shapes,prior,Path(__file__),HERE/'overlap_shared_entry_orbits.py',HERE/'overlap_commuting_differences.py']
    out=dict(coordinates='N1443 template offsets; E4 raw57, E5 raw58, W4 raw59 skipping raw67',tested_after_pair_filter=counts,accepted=accepted,controls=controls,certificates_for_raw96=certificates,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':
    main()

