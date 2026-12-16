"""Replay the four archived N1638 keys and compare within-tail letter equalities."""
import hashlib
import itertools
import json
from pathlib import Path

from crib_seed_unknown_classes import rows_for


here = Path(__file__).resolve().parent
sources = [here.parent / 'data/corpus.json', here / 'fork_dynamic_headers.json',
           here / 'fork_constant_physical.json', here / 'crib_seed_unknown_classes.py']
panels, keys, recipe = [json.loads(p.read_bytes()) for p in sources[:3]]
base = rows_for(recipe['seed'])[0]
moves = [base, [(x + 1) % 16 if x < 16 else x for x in base]]
records = []
sites = list(itertools.combinations(range(37, 50), 2))
for key in [keys['positive'], *keys['results'], *keys['opening']]:
    root, tags = key['root'], key['tags']
    assert sorted(root) == list(range(83)) and sum(bool(k) for k in tags) == 37
    for head, tag in enumerate(tags):
        if tag:
            assert tags[moves[tag - 1].index(head)] == 0
    traces = {}
    for name, ciphertext in panels['full'].items():
        deck = root.copy()
        trace = []
        for symbol in ciphertext:
            head = deck.index(symbol)
            if not tags[head]:
                break
            trace.append((head, deck))
            deck = [deck[j] for j in moves[tags[head] - 1]]
        assert len(trace) == key['stops'][name]
        traces[name] = trace
    east, west = traces['E1'], traces['W1']
    assert all(east[t][0] == west[t][0] for t in range(36, 50))
    records.append(dict(key=key['key_sha256'], head36=east[36][0],
                        differences=[sum(a != b for a,b in zip(east[t][1],west[t][1]))
                                     for t in range(37, 50)],
                        equalities=[(a,b) for a,b in sites if east[a][0] == east[b][0]]))

result = dict(coordinates='zero-based header-inclusive raw[37,50), all four previously fitted keys',
              inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
              records=records)
print(json.dumps(result, indent=2))
