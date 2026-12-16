"""Fit the isolated cycle projection at physical and displaced row-pair boundaries."""
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from one_double_cycle import checks, cycle, source

root = source.parents[1]
sys.path.insert(0, str(root))
from eyes import load_corpus, parse_transcription


def scan(job):
    header, shift, rows = job
    results = {m: cycle(rows, 83, m, 5000) for m in range(1, 84)}
    return f'{header}/{shift}', results


if __name__ == '__main__':
    corpus = load_corpus()
    parsed, coords = parse_transcription()
    assert corpus == parsed
    checks()
    jobs = []
    for header in (0, 1):
        for shift in range(26):
            rows = []
            for name, seq in corpus.items():
                pairs = [min(r for r, c in tri) // 2 for tri in coords[name]]
                starts = [i for i in range(1, len(seq)) if pairs[i] != pairs[i-1]]
                assert starts == list(range(26, len(seq), 26))
                cuts = [header] + [i for i in range(header+1, len(seq)) if i % 26 == shift] + [len(seq)]
                rows.extend(seq[a:b] for a, b in zip(cuts, cuts[1:]))
            assert sum(map(len, rows)) == 1036 - 9*header
            jobs.append((header, shift, rows))
    with ProcessPoolExecutor(max_workers=8) as pool:
        results = dict(pool.map(scan, jobs))
    for header in (0, 1):
        for status in ('SAT', 'UNKNOWN'):
            lengths = lambda shift: tuple(m for m, r in results[f'{header}/{shift}'].items() if r['status'] == status)
            print(header, status, lengths(0), Counter(lengths(i) for i in range(1, 26)))
    paths = [source, root/'eyes.py', root/'data/raw/messages.txt', Path(__file__), Path(__file__).with_name('one_double_cycle.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(
        coordinates='All nine panels raw[header,end), clock starts at first included cell and restarts at each cut. Exposed corpus; descriptive comparison, no holdout.',
        hashes={p.name: sha256(p.read_bytes()).hexdigest() for p in paths}, results=results)))
