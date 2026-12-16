"""Read-only baseline verifier. No legacy workspace, third-party libraries, or writes."""
import csv
import hashlib
import json
import sys
import unittest

sys.dont_write_bytecode = True

from eyes import ROOT, load_corpus, parse_transcription
from audit import baseline


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    lines = (ROOT / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
    seen = set()
    for line in lines:
        digest, relative = line.split('  ', 1)
        path = ROOT / relative
        require(path.resolve().is_relative_to(ROOT) and relative not in seen,
                'unsafe or duplicate manifest path')
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
                f'hash mismatch: {relative}')
        seen.add(relative)
    for required in ('eyes.py', 'audit.py', 'verify.py', 'tests/test_core.py',
                     'data/corpus.json', 'data/raw/messages.txt', 'provenance.json',
                     'ledger.csv', 'results/baseline.json', 'archive_index.csv'):
        require(required in seen, f'not covered by manifest: {required}')
    print(f'PASS: {len(seen)} hash-pinned files')

    sources = json.loads((ROOT / 'provenance.json').read_text(encoding='utf-8'))
    for source in sources['copied_inputs']:
        require(hashlib.sha256((ROOT / source['destination']).read_bytes()).hexdigest()
                == source['sha256'], f'source copy mismatch: {source["destination"]}')
    parsed, _ = parse_transcription()
    reference = json.loads((ROOT / 'data/reference_trigrams.json').read_text(encoding='utf-8'))
    require(parsed == load_corpus() == reference['full'], 'corpus representations disagree')
    require(len(parsed['W1']) == 103, 'masked W1 substituted')
    print('PASS: glyph-row parsing == reference trigrams == full analysis corpus')

    expected = json.loads((ROOT / 'results/baseline.json').read_text(encoding='utf-8'))
    require(baseline() == expected, 'baseline differs from independently recomputed checks')
    print('PASS: structural observations and fitted-witness scope reproduced')

    permitted = {'OBSERVED', 'COMPATIBLE', 'FAILED_EXTENSION', 'INVALID_TEST',
                 'UNRESOLVED', 'REPORTED_UNAUDITED'}
    ids = set()
    with (ROOT / 'ledger.csv').open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            require(row['id'] not in ids and row['status'] in permitted, 'invalid ledger row')
            ids.add(row['id'])
            if not row['evidence'].startswith('archive:'):
                require((ROOT / row['evidence']).is_file(), 'missing local ledger evidence')
    print(f'PASS: {len(ids)} scoped ledger entries (historical reports are NOT revalidated)')
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'))
    run = unittest.TextTestRunner(verbosity=1).run(suite)
    require(run.wasSuccessful(), 'unit tests failed')
    print('BASELINE VERIFIED. This is not a decryption claim.')


if __name__ == '__main__':
    try:
        verify()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        sys.exit(1)
