"""Calibration of a boundary-only sliding filter. Local phase origin is arbitrary."""
import hashlib
import json
from pathlib import Path
from collections import Counter
from clock_trigger_training import generate, guard

HERE = Path(__file__).resolve().parent
WIDTH = 32


def prepare(flags):
    marks, ordinary = [], []
    phase = 0
    for i, flag in enumerate(flags):
        (marks if flag else ordinary).append((i, phase))
        phase += 1 + flag
    return marks, ordinary


def accepts(window, pattern):
    marks, ordinary = pattern
    pinned = {window[i]: phase for i, phase in marks}
    if len(pinned) != len(marks):
        return False
    normal = 0
    for i, phase in ordinary:
        slot = pinned.get(window[i])
        if slot is not None:
            normal |= 1 << ((slot-phase) % 83)
    return guard(normal)


def main():
    source = HERE.parent / 'data/corpus.json'
    lengths = [len(row)-1 for row in json.loads(source.read_bytes())['full'].values()]
    records = []
    for k in (24, 37):
        for seed in range(24):
            rows, plain, deck = generate(lengths, k, 185800+seed+100*k)
            flags = [h == 0 for h in plain[-1][29:29+WIDTH]]
            # Independent same-generator decoy, matched to the number of triggers.
            for attempt in range(10000):
                _, other, _ = generate([WIDTH], k, 925000+10000*seed+attempt)
                decoy = [h == 0 for h in other[0]]
                if sum(decoy) == sum(flags) and decoy != flags:
                    break
            else:
                raise RuntimeError('missing matched decoy')
            patterns = [prepare(f) for f in (flags, decoy)]
            counts = Counter()
            for j, row in enumerate(rows):
                for i in range(len(row)-WIDTH+1):
                    window = row[i:i+WIDTH]
                    counts['placements'] += 1
                    for name, pattern in zip(('true','decoy'), patterns):
                        counts[name] += accepts(window, pattern)
            assert accepts(rows[-1][29:29+WIDTH], patterns[0])
            records.append(dict(k=k, seed=seed, key_sha256=hashlib.sha256(bytes(deck)).hexdigest(), **counts))
    return dict(records=records, totals={f:sum(r[f] for r in records) for f in ('placements','true','decoy')},
                frame='body-only [29,61) in synthetic ninth, all contiguous placements in nine bodies; local phase origin absorbed into deck',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'clock_trigger_training.py')})

if __name__ == '__main__':
    print(json.dumps(main()))
