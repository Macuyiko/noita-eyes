"""Retrospective fixed-crib comparison across all cyclic origins of E3."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from allomorph_guarded import guarded
from allomorph_transcribing import QUOTE, passes

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    corpus = HERE.parent / "data/corpus.json"
    panels = json.loads(corpus.read_bytes())["full"]
    assert sum(map(len, panels.values())) == 1036
    row = np.array(panels["E3"])
    text = QUOTE.replace("\n", " ")[41:41 + len(row)]
    alphabet = sorted(set(text))
    ids = np.array([alphabet.index(c) for c in text])
    prior = HERE / "crib_pair_classes.json"
    masks = np.array([[int(v) for v in m] for m in json.loads(prior.read_bytes())["class_masks"][:256]])
    rng = random.Random(1646)
    deck = rng.sample(range(83), 83)
    root = deck.copy()
    moves = []
    for group in range(2):
        heads = np.flatnonzero(masks[0] == group).tolist()
        targets = rng.sample(range(len(alphabet), 83), len(heads))
        move = dict(zip(heads, targets))
        pool = iter(rng.sample(sorted(set(range(83)) - set(targets)), 83-len(heads)))
        moves.append([move[j] if j in move else next(pool) for j in range(83)])
    plant = []
    for head in ids:
        plant.append(deck[head])
        deck = np.array(deck)[np.argsort(moves[masks[0,head]])].tolist()
    results = {}
    for kind, stream in [('E3', row), ('plant', plant)]:
        records = []
        for offset in range(len(row)):
            ct = np.roll(stream, -offset)
            counts = []
            for fn in (passes, guarded):
                if not fn(ids, ct, ids, 83):
                    counts.append(None)
                else:
                    counts.append(sum(bool(fn(ids, ct, m[ids], 83)) for m in masks))
            records.append(counts)
        results[kind] = records
    assert guarded(ids, np.array(plant), masks[0,ids], 83)
    inputs = [Path(__file__), prior, corpus, HERE/'allomorph_guarded.py', HERE/'allomorph_transcribing.py', HERE/'naugam_transcribing_scan.py']
    out = dict(results=results, columns=['ordinary','structural_no_doubles'], null_means='fails with independent letter moves', coordinates='E3 raw[0:137), rotated left by record index; literal source[41:178)', masks='first 256 N1616', hashes={p.name:digest(p) for p in inputs}, plant_key_sha256=hashlib.sha256(json.dumps([root,moves,masks[0].tolist()]).encode()).hexdigest())
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    for k, rows in results.items():
        for j in range(2):
            vals=[r[j] for r in rows[1:] if r[j] is not None]
            print(k,j,rows[0][j],len(vals),sum(v>=rows[0][j] for v in vals), min(vals,default=None),max(vals,default=None))


if __name__ == '__main__':
    main()
