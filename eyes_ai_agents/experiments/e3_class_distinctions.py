"""Pair mergers and binary shuffle assignments at the previously exposed N1607 crib."""
import hashlib
import itertools
import json
import random
from pathlib import Path

import numpy as np
from allomorph_guarded import QUOTE, ROOT, controls, encode, guarded, passes


def main():
    corpus = ROOT / 'data/corpus.json'
    row = json.loads(corpus.read_bytes())['full']['E3']
    word = QUOTE.replace('\n', ' ')[41:41 + len(row)]
    pt, _ = encode(word, 'free')
    assert len(pt) == len(row) == 137
    letters = list(dict.fromkeys(word))
    k = len(letters)
    rng = random.Random(1717)
    assignments = [[rng.randrange(2) for _ in letters] for _ in range(256)]
    result = {}
    for label, ct in [('E3', row), ('rotation', row[68:] + row[:68])]:
        for check in (passes, guarded):
            def admissible(groups):
                return bool(check(pt, np.array(ct), np.array(groups)[pt], 83))

            incompatible = []
            for a, b in itertools.combinations(range(k), 2):
                groups = list(range(k))
                groups[b] = a
                if not admissible(groups):
                    incompatible.append([letters[a], letters[b]])
            survivors = [i for i, groups in enumerate(assignments) if admissible(groups)]
            triples = []
            core = []
            if admissible(range(k)):
                for a, b, c in itertools.combinations(range(k), 3):
                    if any(list(pair) in incompatible for pair in
                           itertools.combinations([letters[a], letters[b], letters[c]], 2)):
                        continue
                    groups = list(range(k))
                    groups[b] = groups[c] = a
                    if not admissible(groups):
                        triples.append([letters[a], letters[b], letters[c]])
                # Minimize the one-class failure by freeing characters one at a time.
                active = set(range(k))
                for a in range(k):
                    left = active - {a}
                    if not admissible([k if i in left else i for i in range(k)]):
                        active = left
                core = [letters[i] for i in sorted(active)]
            result[label + '_' + check.__name__] = dict(
                free=admissible(range(k)), single=admissible([0] * k),
                incompatible=incompatible, minimalTriples=triples, minimalSharedGroup=core,
                binarySurvivors=survivors,
                firstBinaryClass=([c for c, g in zip(letters, assignments[survivors[0]]) if g]
                                  if survivors else None))
    out = dict(results=result, letters=letters, word=word, seed=1717, plants=controls(),
               coordinates='E3 raw[0,137), source literal[41,178); retrospective',
               hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                       [corpus, Path(__file__), Path(__file__).with_name('allomorph_guarded.py'),
                        Path(__file__).with_name('allomorph_transcribing.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out, indent=2))
    for name, r in result.items():
        print(name, k, r['single'], r['free'], len(r['incompatible']),
              r['minimalTriples'], r['minimalSharedGroup'], len(r['binarySurvivors']))


if __name__ == '__main__':
    main()
