"""N39 exact repeat-selector bound. No initial-key or language search."""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SEED = 2026102839
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
CORPUS_HASH = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
REFERENCES = ('NEW_MECHANISM_PRIOR_ART_20261024.md', 'MOVE_TO_FRONT_RECENCY_PROBE.md', 'MOVE_TO_FRONT_STRIDE_SCREEN.md')
LEGACY = ROOT.parent / 'eyes' / 'petri'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def repeats(row):
    previous = {}
    output = []
    for t, card in enumerate(row):
        if card in previous:
            u = previous[card]
            output.append(len(set(row[u + 1:t])))
        else:
            output.append(None)
        previous[card] = t
    return output


def decode(row, initial, back=False):
    deck, ranks = list(initial), []
    for card in row:
        ranks.append(deck.index(card))
        deck.remove(card)
        if back:
            deck.append(card)
        else:
            deck.insert(0, card)
    return ranks


def encode(selectors, initial):
    deck, raw = list(initial), []
    for selector in selectors:
        card = deck.pop(selector)
        raw.append(card)
        deck.insert(0, card)
    return raw


def preflight():
    tiny_rows, tiny_cases, unresolved_without_key = [], 0, 0
    for row in itertools.product(range(4), repeat=5):
        expected = repeats(row)
        forced = sorted({r for r in expected if r is not None})
        minimum = 5
        for initial in itertools.permutations(range(4)):
            front = decode(row, initial)
            back = decode(row, initial[::-1], True)
            assert back == [3 - r for r in front]
            assert all(e is None or e == r for e, r in zip(expected, front))
            assert len(set(front)) >= len(forced)
            minimum = min(minimum, len(set(front)))
            tiny_cases += 1
        for cap in range(5):
            assert not (len(forced) > cap and minimum <= cap)
            unresolved_without_key += len(forced) <= cap < minimum
        tiny_rows.append([list(row), expected, minimum])
    assert tiny_cases == 24576

    rng = random.Random(SEED + 100)
    random_rows = []
    for i in range(64):
        for j in range(3):
            initial = rng.sample(range(17), 17)
            row = [rng.randrange(17) for _ in range(60)]
            expected = repeats(row)
            front, back = decode(row, initial), decode(row, initial[::-1], True)
            assert back == [16 - r for r in front]
            assert all(e is None or e == r for e, r in zip(expected, front))
            random_rows.append([i, j, digest(initial), digest(row), expected, front])

    positives = []
    for i in range(16):
        rng = random.Random(SEED + 200 + i)
        initial = rng.sample(range(83), 83)
        active = [82] + rng.sample(range(1, 82), 29)
        selectors = {name: [rng.choice(active) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
        raw = {name: encode(row, initial) for name, row in selectors.items()}
        rank_rows = {name: repeats(row) for name, row in raw.items()}
        for name in NAMES:
            assert decode(raw[name], initial) == selectors[name]
            assert all(e is None or e == r for e, r in zip(rank_rows[name], selectors[name]))
        full_support = sorted({r for row in rank_rows.values() for r in row if r is not None})
        train_support = sorted({r for name, row in rank_rows.items() for r in row[:2 * len(row) // 3] if r is not None})
        assert len(train_support) <= len(full_support) <= 30
        positives.append({'index': i, 'initial_sha256': digest(initial), 'active_sha256': digest(active),
                          'raw_sha256': digest(raw), 'selectors_sha256': digest(selectors),
                          'repeat_codes_sha256': digest(rank_rows), 'training_support': train_support,
                          'full_support': full_support, 'raw_coverage': len({c for row in raw.values() for c in row}),
                          'selector_coverage': len({r for row in selectors.values() for r in row})})

    boundaries = []
    for i in range(8):
        rng = random.Random(SEED + 300 + i)
        initial = rng.sample(range(83), 83)
        for k in (30, 31):
            selectors = [k] * (k + 1) + list(range(1, k + 1))
            raw = encode(selectors, initial)
            ranks = repeats(raw)
            assert ranks == [None] * (k + 1) + list(range(1, k + 1))
            assert len(set(r for r in ranks if r is not None)) == k
            assert decode(raw, initial) == selectors
            boundaries.append([i, k, digest(initial), digest(raw), digest(ranks), k > 30])
    return {'tiny_streams': 1024, 'tiny_initial_key_stream_cases': tiny_cases,
            'tiny_records_sha256': digest(tiny_rows),
            'tiny_cap_survivors_without_key_retained_unknown': unresolved_without_key,
            'random_degree17_fixtures': 64, 'random_rows': 192, 'random_records_sha256': digest(random_rows),
            'full_positives': positives, 'boundary_pairs': 8, 'boundaries_sha256': digest(boundaries)}


def analyze(raw):
    streams = {name: repeats(row) for name, row in raw.items()}
    events = []
    for name, row in raw.items():
        previous = {}
        for t, card in enumerate(row):
            if card in previous:
                u = previous[card]
                intervening = sorted(set(row[u + 1:t]))
                events.append({'panel': name, 'position': t, 'previous_position': u,
                               'card': card, 'interval': [u + 1, t],
                               'intervening_labels': intervening, 'front_rank': len(intervening),
                               'back_rank': 82 - len(intervening)})
            previous[card] = t
    train_events = [e for e in events if e['position'] < 2 * len(raw[e['panel']]) // 3]
    training = sorted({e['front_rank'] for e in train_events})
    full = sorted({e['front_rank'] for e in events})
    seen, certificate = set(), []
    if len(training) > 30:
        for e in train_events:
            if e['front_rank'] not in seen:
                seen.add(e['front_rank'])
                certificate.append(e)
                if len(certificate) == 31:
                    break
    return {'cap': 30, 'status': 'EXCLUDED_CAP30_PURE_ENDPOINT' if len(training) > 30 else 'UNKNOWN_NECESSARY_BOUND',
            'repeat_codes': streams, 'events': events, 'training_repeat_cells': len(train_events),
            'full_repeat_cells': len(events), 'training_forced_support': training,
            'full_forced_support': full, 'certificate': certificate,
            'key': None, 'key_sha256': None}


def main():
    output = ROOT / 'results/endpoint_support.json'
    assert not output.exists(), 'Preserve original N39 result'
    gates = preflight()
    print('PASS: N39tiny/reversal/random/full-positive/exact-boundary calibration', flush=True)
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == CORPUS_HASH
    raw = json.loads(corpus_path.read_text())['full']
    assert tuple(len(raw[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    target = analyze(raw)
    controls = []
    for i in range(32):
        rng = random.Random(SEED + 400 + i)
        rename = rng.sample(range(83), 83)
        renamed = {name: [rename[c] for c in row] for name, row in raw.items()}
        other = analyze(renamed)
        for field in ('repeat_codes', 'training_forced_support', 'full_forced_support', 'status', 'training_repeat_cells', 'full_repeat_cells'):
            assert other[field] == target[field]
        controls.append({'index': i, 'raw_sha256': digest(renamed), 'analysis_sha256': digest(other),
                         'status': other['status']})
    paths = [corpus_path, HERE / 'PROTOCOL.md', Path(__file__), HERE / 'check.py', ROOT / 'docs/RANK_INITIAL_STATE.md']
    report = {'schema': 'eyes-endpoint-support-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'key_fits': 0, 'language_fits': 0, 'plaintext_equalities_used': 0,
              'gates': gates, 'target': target, 'invariance_controls': controls,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'historical_read_only_references': [{'path': str(LEGACY / name), 'sha256': sha(LEGACY / name)} for name in REFERENCES],
              'scope': 'Pure front/back endpoint update, <=30fixedselector ranks, arbitrary per-panel initialdecks; not homophony or cipheridentification.',
              'run_status': 'finished;independent audit pending'}
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Target:', target['status'], 'training support', len(target['training_forced_support']),
          'full support', len(target['full_forced_support']), 'certificate', len(target['certificate']))
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
