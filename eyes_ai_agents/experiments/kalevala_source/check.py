"""N54 independent source/grouped-pair/vectorized equality and key checks.

No new producer imports. Reuses only N53 independent direct-equation auditing.
"""
import csv
import hashlib
import io
import itertools
import json
import random
import sys
import urllib.parse
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.source_linear import check as algebra
from experiments.source_linear import audit as prior_audit
from experiments.overlap_blocks.check import raw_controls

HERE = Path(__file__).resolve().parent
NAMES, LENGTHS = prior_audit.NAMES, prior_audit.LENGTHS
sha, digest = algebra.sha, algebra.digest


def source_check():
    manifest = json.loads((HERE / 'source_manifest.json').read_text(encoding='utf-8'))
    receipt = json.loads((HERE / 'resources/receipt.json').read_text(encoding='utf-8'))
    assert sha(HERE / 'source_manifest.json') == 'b83afcd3d70b24607243279dd70d5f19adcee3fc1e50c0a49bf9c2c11136ba4a'
    assert sha(HERE / 'resources/receipt.json') == manifest['receipt_sha256']
    assert sha(HERE / 'PROTOCOL.md') == manifest['protocol_sha256'] == receipt['protocol_sha256']
    assert sha(HERE / 'discovery.json') == receipt['discovery_sha256']
    assert sha(HERE / 'acquire.py') == receipt['acquirer_sha256']
    assert len(receipt['requests']) == 2
    assert receipt['requests'] == [manifest['metadata'], manifest['text']]
    for item in receipt['requests']:
        assert item['status'] == 200 and item['body_complete'] and len(item['redirects']) <= 3
        assert sha(ROOT / item['path']) == item['sha256'] and (ROOT / item['path']).stat().st_size == item['bytes']
    metadata = (ROOT / manifest['metadata']['path']).read_text(encoding='utf-8-sig')

    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links = []

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == 'a' and 'href' in a:
                self.links.append(urllib.parse.urljoin(manifest['metadata']['final_url'], a['href']))

    parser = Links()
    parser.feed(metadata)
    assert manifest['text']['url'] in parser.links
    assert 'Crawford, John Martin' in metadata and 'English' in metadata
    original = (ROOT / manifest['text']['path']).read_text(encoding='utf-8-sig')
    assert 'JOHN MARTIN CRAWFORD' in original and 'Language: English' in original
    values, text_hash = prior_audit.normalize(ROOT / manifest['text']['path'])
    assert len(values) == manifest['normalized_letters'] == 643025
    assert text_hash == manifest['normalized_sha256'] and len(values) - 1036 + 1 == manifest['candidate_offsets'] == 641990
    localization = ROOT / 'experiments/book_source/resources/common.csv'
    assert sha(localization) == manifest['motivation_source_sha256'] == '85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
    rows = csv.reader(io.StringIO(localization.read_text(encoding='utf-8-sig'), newline=''))
    header = next(rows)
    assert header.count('en') == 1
    col = header.index('en')
    motivation = {r[0]: r[col] for r in rows if r and r[0] in {'item_mcguffin_12', 'action_kantele_a'}}
    assert motivation == manifest['motivation'] == {'item_mcguffin_12': 'Sampo', 'action_kantele_a': 'Kantele - note A'}
    return values, manifest


def grouped(raw):
    groups, at = defaultdict(list), 0
    for panel, row in raw.items():
        for t in range(2 * len(row) // 3):
            pair = (0 if t == 0 else row[t - 1]), row[t]
            groups[pair].append((at + t, panel, t))
        at += len(row)
    records = []
    for pair, occurrences in groups.items():
        first = occurrences[0]
        for later in occurrences[1:]:
            records.append({'pair': list(pair), 'first': [first[1], first[2]], 'second': [later[1], later[2]],
                            'source_positions': [first[0], later[0]]})
    return sorted(records, key=lambda r: r['source_positions'][1])


def independent_filter(values, records, length, limit):
    tested = min(len(values) - length + 1, limit)
    offsets = np.arange(tested)
    failure = np.full(tested, 65535, dtype=np.uint16)
    # Reverse constraint order, overwrite lower indices: smallest failing certificate wins.
    for index in reversed(range(len(records))):
        a, b = records[index]['source_positions']
        failure[values[offsets + a] != values[offsets + b]] = index
    return failure, tested == len(values) - length + 1


def classify_direct(original):
    consistent, known, rows = algebra.rref(original, 107, 83)
    if not consistent:
        return 1
    # Canonical affine variable forms from the independent107variable RREF.
    forms = np.zeros((107, 108), dtype=np.int64)
    for j in range(107):
        forms[j, j] = 1
    for row in rows:
        pivot = next((j for j in reversed(range(107)) if row[j]), None)
        if pivot is not None:
            assert row[pivot] == 1
            forms[pivot, :107] = -np.array(row[:107], dtype=np.int64) % 83
            forms[pivot, pivot] = 0
            forms[pivot, 107] = row[107]
    q = np.zeros((83, 108), dtype=np.int64)
    q[1, 107] = 1
    q[2:] = forms[:81]
    increments = forms[81:]
    if len({tuple(row) for row in q}) != 83:
        return 2
    if any(not np.any(row) for row in increments) or len({tuple(row) for row in increments}) != 26:
        return 2
    return 3 if all(v is not None for v in known[:81]) else 4


def fit_check(raw, values, fit, expected_length=1036):
    records = grouped(raw)
    assert fit['constraints'] == records and fit['raw_sha256'] == digest(raw)
    wp, sp = ROOT / fit['witnesses_path'], ROOT / fit['statuses_path']
    assert sha(wp) == fit['witnesses_sha256'] and sha(sp) == fit['statuses_sha256']
    witnesses = np.frombuffer(wp.read_bytes(), dtype='<u2')
    statuses = np.frombuffer(sp.read_bytes(), dtype=np.uint8)
    independent, complete = independent_filter(values, records, expected_length, 2000000)
    assert np.array_equal(witnesses, independent)
    assert fit['complete'] == complete and fit['candidates_tested'] == len(statuses) == len(witnesses)
    kept = np.flatnonzero(witnesses == 65535).tolist()
    assert kept == fit['prefilter_survivors'] and fit['linear_calls'] == len(kept)
    assert np.all(statuses[witnesses != 65535] == 0)
    # Original107variable equations are independently solved on EVERY filter survivor.
    for offset in kept:
        text = values[offset:offset + expected_length].tolist()
        original = algebra.direct_rows(raw, text, 83, 26)
        assert int(statuses[offset]) == classify_direct(original)
    assert fit['status_counts'] == {str(j): int(np.count_nonzero(statuses == j)) for j in range(5)}
    survivors = np.flatnonzero(statuses >= 3).tolist()
    assert fit['survivors'] == survivors and fit['selected_offset'] == (survivors[0] if survivors else None)
    return {'offsets_checked': len(statuses), 'pair_constraints': len(records),
            'prefilter_survivors': len(kept), 'final_survivors': len(survivors)}


def plant_check(p, values):
    i = p['index']
    seed = int.from_bytes(hashlib.sha256(f'N54|2026102954|plant|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff
    rng = random.Random(seed)
    q = [0, 1] + rng.sample(range(2, 83), 81)
    s = rng.sample(range(1, 83), 26)
    offset = rng.randrange(len(values) - 1036 + 1)
    assert (p['q'], p['s'], p['offset']) == (q, s, offset)
    text = values[offset:offset + 1036].tolist()
    at = 0
    for panel, n in zip(NAMES, LENGTHS):
        assert p['plain'][panel] == text[at:at + n]
        coordinate = 0
        for t, c in enumerate(p['plain'][panel]):
            coordinate = (coordinate + s[c]) % 83
            assert p['raw'][panel][t] == q.index(coordinate)
        at += n
    assert p['key_sha256'] == digest({'q': q, 's': s})
    assert p['raw_sha256'] == digest(p['raw']) and p['plain_sha256'] == digest(p['plain'])


def fixture_negatives():
    raw = {'A': [0, 1, 0, 1], 'B': [0, 1, 1, 0]}
    actual = grouped(raw)
    assert actual
    rejected = []
    for name in ('raw_value', 'coordinate', 'missing_equality'):
        altered = json.loads(json.dumps(actual))
        if name == 'raw_value':
            altered[0]['pair'][0] = 99
        elif name == 'coordinate':
            altered[0]['second'][1] = 99
        else:
            altered.pop()
        assert altered != grouped(raw)
        rejected.append(name)
    witness, done = independent_filter(np.array([0, 1, 1, 0, 1, 1, 0, 0]), actual, 8, 2)
    assert done and witness[0] != 65535
    assert not np.array_equal(witness, np.array([65535], dtype=np.uint16))
    rejected.append('false_candidate_pass')
    return rejected


def preflight_check(report):
    values, _ = source_check()
    for path, expected in report['hashes'].items():
        assert sha(ROOT / path) == expected, path
    assert len(report['tiny']) == 64
    tiny_tests = 0
    for item in report['tiny']:
        raw, source = item['raw'], np.array(item['source'], dtype=np.int64)
        records = grouped(raw)
        assert item['constraints'] == records
        expected, complete = independent_filter(source, records, 8, 2000000)
        assert expected.tolist() == item['witnesses'] and complete
        for offset in range(5):
            # Exhaust ALL16binary pair->letter dictionaries, not the grouping algorithm.
            any_map = False
            for mapping in itertools.product(range(2), repeat=4):
                match, at = True, 0
                for row in raw.values():
                    for t in range(2):
                        previous = 0 if t == 0 else row[t - 1]
                        match &= mapping[2 * previous + row[t]] == source[offset + at + t]
                    at += len(row)
                any_map |= match
            assert any_map == (expected[offset] == 65535)
            tiny_tests += 1
        changed = source.copy()
        for t in (2, 3, 6, 7):
            changed[t] ^= 1
        original0 = independent_filter(source, records, 8, 1)[0]
        changed0 = independent_filter(changed, records, 8, 1)[0]
        assert np.array_equal(original0, changed0)
    assert report['negative_fixtures'] == fixture_negatives()
    assert report['budgets'] == {'0': [0, False], '1': [1, False], '5': [5, True]}
    gates, entries, keys = [], [], set()
    assert len(report['calibration']) == 4
    for i, entry in enumerate(report['calibration']):
        p = entry['plant']
        assert p['index'] == i
        plant_check(p, values)
        assert p['key_sha256'] not in keys
        keys.add(p['key_sha256'])
        seen = sorted({c for row in p['raw'].values() for c in row[:2 * len(row) // 3]})
        assert entry['prefix_labels'] == seen
        if seen != list(range(83)):
            assert entry['status'] == 'UNKNOWN_COVERAGE' and entry['fit'] is None
            gates.append(False)
            continue
        summary = fit_check(p['raw'], values, entry['fit'])
        assert p['offset'] in entry['fit']['prefilter_survivors']
        model = dict(entry['fit'], evaluation=entry['evaluation'])
        prior_audit.selected_check(p, model, values)
        gate = entry['evaluation']['gate_passed'] and entry['fit']['complete']
        gates.append(gate)
        entries.append(dict(index=i, **summary))
    assert report['calibration_gate_passed'] == all(gates)
    assert report['target_fits'] == 0
    return {'tiny_offset_oracles': tiny_tests, 'fixed_decoder_assignments': tiny_tests * 16,
            'negative_fixtures': 4, 'budget_tests': 3, 'suffix_nonleak_cases': 64,
            'plants': entries, 'calibration_gate_passed': all(gates)}
