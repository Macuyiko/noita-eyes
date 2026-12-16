"""Independent N39 recency-list/position-table and coordinate-certificate audit."""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026102839
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def known_ranks(row):
    recency, ranks = [], []
    for c in row:
        if c in recency:
            rank = recency.index(c)
            ranks.append(rank)
            recency.pop(rank)
        else:
            ranks.append(None)
        recency.insert(0, c)
    return ranks


def table_decode(raw, initial, back=False):
    positions = [initial.index(c) for c in range(len(initial))]
    output = []
    for c in raw:
        rank = positions[c]
        output.append(rank)
        for other in range(len(initial)):
            if other != c:
                if back and positions[other] > rank:
                    positions[other] -= 1
                elif not back and positions[other] < rank:
                    positions[other] += 1
        positions[c] = len(initial) - 1 if back else 0
    return output


def table_encode(selectors, initial):
    positions = [initial.index(c) for c in range(len(initial))]
    output = []
    for rank in selectors:
        c = positions.index(rank)
        output.append(c)
        for other in range(len(initial)):
            if positions[other] < rank:
                positions[other] += 1
        positions[c] = 0
    return output


def preflight():
    tiny_records, tiny_cases, unresolved = [], 0, 0
    for raw in itertools.product(range(4), repeat=5):
        expected = known_ranks(raw)
        forced = {x for x in expected if x is not None}
        minimum = 4
        for key in itertools.permutations(range(4)):
            front = table_decode(raw, key)
            back = table_decode(raw, key[::-1], True)
            assert back == [3 - x for x in front]
            assert all(x is None or x == y for x, y in zip(expected, front))
            assert len(forced) <= len(set(front))
            minimum = min(minimum, len(set(front)))
            tiny_cases += 1
        unresolved += sum(len(forced) <= cap < minimum for cap in range(5))
        tiny_records.append([list(raw), expected, minimum])
    assert tiny_cases == 24576

    rng = random.Random(SEED + 100)
    random_records = []
    for i in range(64):
        for j in range(3):
            key = rng.sample(range(17), 17)
            raw = [rng.randrange(17) for _ in range(60)]
            expected = known_ranks(raw)
            front = table_decode(raw, key)
            back = table_decode(raw, key[::-1], True)
            assert back == [16 - r for r in front]
            assert all(e is None or e == r for e, r in zip(expected, front))
            random_records.append([i, j, digest(key), digest(raw), expected, front])

    positives = []
    for i in range(16):
        rng = random.Random(SEED + 200 + i)
        key = rng.sample(range(83), 83)
        active = [82] + rng.sample(range(1, 82), 29)
        selectors = {name: [rng.choice(active) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
        raw = {name: table_encode(row, key) for name, row in selectors.items()}
        ranks = {name: known_ranks(row) for name, row in raw.items()}
        for name in NAMES:
            assert table_decode(raw[name], key) == selectors[name]
            assert all(e is None or e == r for e, r in zip(ranks[name], selectors[name]))
            assert table_decode(raw[name], key[::-1], True) == [82 - r for r in selectors[name]]
        training = sorted({r for row in ranks.values() for r in row[:2 * len(row) // 3] if r is not None})
        full = sorted({r for row in ranks.values() for r in row if r is not None})
        assert len(training) <= len(full) <= 30
        positives.append({'index': i, 'initial_sha256': digest(key), 'active_sha256': digest(active),
                          'raw_sha256': digest(raw), 'selectors_sha256': digest(selectors),
                          'repeat_codes_sha256': digest(ranks), 'training_support': training,
                          'full_support': full, 'raw_coverage': len({c for row in raw.values() for c in row}),
                          'selector_coverage': len({r for row in selectors.values() for r in row})})
    boundaries = []
    for i in range(8):
        rng = random.Random(SEED + 300 + i)
        key = rng.sample(range(83), 83)
        for k in (30, 31):
            selectors = [k] * (k + 1) + list(range(1, k + 1))
            raw = table_encode(selectors, key)
            ranks = known_ranks(raw)
            assert ranks == [None] * (k + 1) + list(range(1, k + 1))
            assert table_decode(raw, key) == selectors
            boundaries.append([i, k, digest(key), digest(raw), digest(ranks), k > 30])
    return {'tiny_streams': 1024, 'tiny_initial_key_stream_cases': tiny_cases,
            'tiny_records_sha256': digest(tiny_records),
            'tiny_cap_survivors_without_key_retained_unknown': unresolved,
            'random_degree17_fixtures': 64, 'random_rows': 192, 'random_records_sha256': digest(random_records),
            'full_positives': positives, 'boundary_pairs': 8, 'boundaries_sha256': digest(boundaries)}


def analyze(raw):
    streams = {name: known_ranks(row) for name, row in raw.items()}
    events = []
    for name, row in raw.items():
        for t, rank in enumerate(streams[name]):
            if rank is None:
                continue
            c = row[t]
            # Independent source reconstruction, not the producer's prior-index dictionary.
            u = next(i for i in range(t - 1, -1, -1) if row[i] == c)
            intervening = sorted(set(row[u + 1:t]))
            assert len(intervening) == rank and c not in intervening
            events.append({'panel': name, 'position': t, 'previous_position': u,
                           'card': c, 'interval': [u + 1, t], 'intervening_labels': intervening,
                           'front_rank': rank, 'back_rank': 82 - rank})
    training = [e for e in events if e['position'] < 2 * len(raw[e['panel']]) // 3]
    train_support = sorted({e['front_rank'] for e in training})
    full_support = sorted({e['front_rank'] for e in events})
    certificate, encountered = [], set()
    if len(train_support) > 30:
        for event in training:
            rank = event['front_rank']
            if rank not in encountered:
                encountered.add(rank)
                certificate.append(event)
                if len(certificate) == 31:
                    break
        assert len(certificate) == len({e['back_rank'] for e in certificate}) == 31
    return {'cap': 30, 'status': 'EXCLUDED_CAP30_PURE_ENDPOINT' if len(train_support) > 30 else 'UNKNOWN_NECESSARY_BOUND',
            'repeat_codes': streams, 'events': events, 'training_repeat_cells': len(training),
            'full_repeat_cells': len(events), 'training_forced_support': train_support,
            'full_forced_support': full_support, 'certificate': certificate,
            'key': None, 'key_sha256': None}


def main():
    path = ROOT / 'results/endpoint_support.json'
    output = ROOT / 'results/endpoint_support_audit.json'
    assert not output.exists(), 'Preserve original N39 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-endpoint-support-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open' and report['analysis_symbols_loaded'] == 1036
    assert report['key_fits'] == report['language_fits'] == report['plaintext_equalities_used'] == 0
    assert report['run_status'] == 'finished;independent audit pending'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    for reference in report['historical_read_only_references']:
        assert sha(reference['path']) == reference['sha256']
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert report['gates'] == preflight()
    raw = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(raw[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    target = analyze(raw)
    assert report['target'] == target
    assert len(report['invariance_controls']) == 32
    for i, control in enumerate(report['invariance_controls']):
        rng = random.Random(SEED + 400 + i)
        renaming = rng.sample(range(83), 83)
        renamed = {name: [renaming[c] for c in row] for name, row in raw.items()}
        result = analyze(renamed)
        assert result['repeat_codes'] == target['repeat_codes']
        assert result['training_forced_support'] == target['training_forced_support']
        assert result['full_forced_support'] == target['full_forced_support']
        assert result['status'] == target['status']
        assert control == {'index': i, 'raw_sha256': digest(renamed), 'analysis_sha256': digest(result), 'status': result['status']}
    audit = {'schema': 'eyes-endpoint-support-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'tiny_initial_key_stream_cases': 24576,
             'random_fixture_rows': 192, 'full_positive_plants': 16, 'boundary_pairs': 8,
             'target_repeat_cells_verified': len(target['events']), 'certificate_ranks_verified': len(target['certificate']),
             'training_forced_support_count': len(target['training_forced_support']),
             'full_forced_support_count': len(target['full_forced_support']),
             'invariance_controls_verified': 32, 'status': target['status'],
             'scope': 'Only pure endpoint movement with <=30deterministicselector ranks; no homophonic-rank exclusion, initial-key recovery or plaintext.'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent recency/position-table/source-certificate/reversal/boundary/control audit')
    print('Decision:', audit['status'], 'training/full rank counts', audit['training_forced_support_count'], audit['full_forced_support_count'])
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
