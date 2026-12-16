"""Necessary closure with one arbitrary exceptional letter on the space bank."""
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

from crib_exchange_commutation import collision
from crib_exchange_residence import QUOTE, propagate, residence_chart


def exceptions(txt, row, candidates):
    states, _, segments, _ = propagate(txt, row, 42, 83)
    obs, life, alphabet, _ = residence_chart(txt, row, states, segments, 1)
    results = {}
    for letter in candidates:
        index = alphabet.index(letter)
        epoch_segments = defaultdict(set)
        epoch = 0
        for char, seg in zip(txt, segments):
            epoch_segments[epoch].add(seg)
            if char == ' ':
                epoch_segments[epoch].add(seg + 1)
            epoch += char == letter
        chart, lives = [], {}
        for node, head, counts in obs:
            epoch = int(counts[index])
            key = (epoch, *node)
            # Counts before the epoch are a common translation absorbed into
            # each new residence coordinate. Never compare across epochs.
            chart.append((key, head, counts))
            lives[key] = {(epoch, seg) for seg in life[node] if seg in epoch_segments[epoch]}
        results[letter] = collision(chart, lives, alphabet)
    return results


def main():
    here = Path(__file__).resolve().parent
    corpus = here.parent / 'data/corpus.json'
    rows = json.loads(corpus.read_bytes())['full']
    assert sum(map(len, rows.values())) == 1036
    row = rows['E3']
    txt = QUOTE.replace('\n', ' ').replace('us the reveal', 'us to reveal')[6:6+len(row)]
    alphabet = sorted(set(txt) - {' '})
    rng = random.Random(1628)
    controls = []
    for exceptional in alphabet:
        heads = dict(zip(sorted(set(txt)), rng.sample(range(83), len(set(txt)))))
        h = heads[' ']
        if h >= 42:
            heads = {a: (0 if x == h else h if x == 0 else x) for a, x in heads.items()}
        h, q = heads[' '], rng.randrange(42, 83)
        moves = {}
        for a in alphabet:
            shift = rng.randrange(42)
            bank = rng.sample(range(42), 42) if a == exceptional else [(x + shift) % 42 for x in range(42)]
            moves[a] = bank + rng.sample(range(42, 83), 41)
        moves[' '] = list(range(83))
        moves[' '][h], moves[' '][q] = q, h
        root = rng.sample(range(83), 83)
        deck, ct = root, []
        for a in txt:
            ct.append(deck[heads[a]])
            deck = [deck[x] for x in moves[a]]
        assert exceptions(txt, ct, [exceptional])[exceptional] is None
        controls.append(hashlib.sha256(json.dumps([root, heads, moves]).encode()).hexdigest())
    results = exceptions(txt, row, alphabet)
    print({a: bool(v) for a, v in results.items()})
    files = [corpus, Path(__file__), here/'crib_exchange_residence.py', here/'crib_exchange_commutation.py', here/'naugam_transcribing_scan.py']
    here.joinpath('crib_exceptional_move.json').write_text(json.dumps(dict(
        results=results, controls=controls, coordinates='E3 raw[0:137), edited literal source offset 6; previously examined',
        hashes={f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))

if __name__ == '__main__':
    main()
