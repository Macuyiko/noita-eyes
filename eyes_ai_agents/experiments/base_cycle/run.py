"""N40 exact repeat-gap constraint; no unknown-key or language fitting."""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SEED = 2026102840
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def add_record(checksum, record):
    checksum.update((json.dumps(record, separators=(',', ':')) + '\n').encode())


def orbit(f):
    values, p = [0], f[0]
    while p != 0:
        assert p not in values
        values.append(p)
        p = f[p]
    return values


def encode(selectors, f, initial):
    pi = [f.index(p) for p in range(len(f))]
    deck, raw = list(initial), []
    for h in selectors:
        deck = [deck[p] for p in pi]
        deck[0], deck[h] = deck[h], deck[0]
        raw.append(deck[0])
    return raw


def decode(raw, f, initial):
    pi = [f.index(p) for p in range(len(f))]
    deck, selectors = list(initial), []
    for card in raw:
        deck = [deck[p] for p in pi]
        h = deck.index(card)
        selectors.append(h)
        deck[0], deck[h] = deck[h], deck[0]
    return selectors


def eligible(row, selectors, powers):
    previous, records = {}, []
    for t, card in enumerate(row):
        if card in previous:
            u = previous[card]
            d = t - u
            if d <= len(powers):
                predicted = powers[d % len(powers)]
                assert selectors[t] == predicted
                records.append([u, t, d, predicted])
        previous[card] = t
    assert len({e[2] for e in records}) <= len(set(selectors))
    return records


def preflight():
    checksum = hashlib.sha256()
    cases, eligible_cells, by_cycle = 0, 0, [0] * 5
    keys = list(itertools.permutations(range(4)))
    words = list(itertools.product(range(4), repeat=5))
    for f in keys:
        powers = orbit(f)
        for initial in keys:
            for selectors in words:
                raw = encode(selectors, f, initial)
                assert decode(raw, f, initial) == list(selectors)
                records = eligible(raw, selectors, powers)
                add_record(checksum, [list(f), list(initial), list(selectors), raw, records])
                cases += 1
                eligible_cells += len(records)
                by_cycle[len(powers)] += 1
    assert cases == 589824 and all(c == 147456 for c in by_cycle[1:])

    plants = []
    for i in range(16):
        rng = random.Random(SEED + 100 + i)
        initial = rng.sample(range(83), 83)
        if i < 8:
            f = rng.sample(range(83), 83)
        else:
            cycle = [0] + rng.sample(range(1, 83), 82)
            f = [0] * 83
            for a, b in zip(cycle, cycle[1:] + cycle[:1]):
                f[a] = b
        active = rng.sample([p for p in range(83) if p != f[0]], 30)
        selectors = {name: [rng.choice(active) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
        raw = {name: encode(row, f, initial) for name, row in selectors.items()}
        powers = orbit(f)
        records = {name: eligible(row, selectors[name], powers) for name, row in raw.items()}
        for name in NAMES:
            assert decode(raw[name], f, initial) == selectors[name]
            assert all(x != y for x, y in zip(raw[name], raw[name][1:]))
        gaps = sorted({e[2] for row in records.values() for e in row})
        assert len(gaps) <= 30
        plants.append({'index': i, 'f_sha256': digest(f), 'initial_sha256': digest(initial),
                       'input_sha256': digest(selectors), 'raw_sha256': digest(raw),
                       'eligible_records_sha256': digest(records), 'zero_cycle_length': len(powers),
                       'eligible_gap_support': gaps,
                       'raw_coverage': len({c for row in raw.values() for c in row}),
                       'actual_selector_support': len({h for row in selectors.values() for h in row})})

    boundaries = []
    f = list(range(1, 83)) + [0]
    for i in range(8):
        rng = random.Random(SEED + 200 + i)
        initial = rng.sample(range(83), 83)
        for k in (30, 31):
            raw, records = {}, {}
            for d in range(2, k + 2):
                selectors = [1] + [0] * (d - 1) + [d]
                row = encode(selectors, f, initial)
                observed = eligible(row, selectors, orbit(f))
                assert observed == [[0, d, d, d]]
                assert len(set(row[:-1])) == len(row) - 1 and row[0] == row[-1]
                raw[str(d)], records[str(d)] = row, observed
            gaps = sorted({e[2] for row in records.values() for e in row})
            assert gaps == list(range(2, k + 2))
            boundaries.append([i, k, digest(initial), digest(raw), digest(records), k > 30])
    return {'tiny_cases': cases, 'tiny_eligible_cells': eligible_cells,
            'tiny_cases_by_cycle': by_cycle, 'tiny_records_sha256': checksum.hexdigest(),
            'full_plants': plants, 'boundary_pairs': 8, 'boundary_records_sha256': digest(boundaries)}


def analyze(raw):
    events = []
    for name, row in raw.items():
        previous = {}
        for t, card in enumerate(row):
            if card in previous:
                u = previous[card]
                events.append({'panel': name, 'previous_position': u, 'position': t,
                               'card': card, 'gap': t - u, 'interval': [u, t + 1],
                               'raw_interval': row[u:t + 1]})
            previous[card] = t
    training = [e for e in events if e['position'] < 2 * len(raw[e['panel']]) // 3]
    bounds = []
    for r in range(1, 84):
        gaps = sorted({e['gap'] for e in training if e['gap'] <= r})
        full_gaps = sorted({e['gap'] for e in events if e['gap'] <= r})
        excluded = len(gaps) > 30
        certificate, seen = [], set()
        if excluded:
            for event in training:
                if event['gap'] <= r and event['gap'] not in seen:
                    seen.add(event['gap'])
                    certificate.append(event)
                    if len(certificate) == 31:
                        break
        bounds.append({'zero_cycle_length': r, 'training_gap_support': gaps,
                       'full_gap_support_diagnostic': full_gaps,
                       'status': 'EXCLUDED_CAP30_CYCLE' if excluded else 'UNKNOWN_NECESSARY_BOUND',
                       'certificate': certificate})
    return {'cap': 30, 'key': None, 'key_sha256': None, 'events': events,
            'training_repeat_cells': len(training), 'full_repeat_cells': len(events),
            'bounds': bounds,
            'excluded_cycle_lengths': [b['zero_cycle_length'] for b in bounds if b['status'] == 'EXCLUDED_CAP30_CYCLE'],
            'unknown_cycle_lengths': [b['zero_cycle_length'] for b in bounds if b['status'] == 'UNKNOWN_NECESSARY_BOUND']}


def main():
    path = ROOT / 'results/base_cycle.json'
    assert not path.exists(), 'Preserve original N40 outcome'
    gates = preflight()
    print('PASS:589824tinymechanicalcases/16fullplants/8boundboundarypairs', flush=True)
    corpus_path = ROOT / 'data/corpus.json'
    assert sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads(corpus_path.read_text())['full']
    assert tuple(len(raw[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    target = analyze(raw)
    controls = []
    for i in range(32):
        rng = random.Random(SEED + 400 + i)
        rename = rng.sample(range(83), 83)
        renamed = {name: [rename[c] for c in row] for name, row in raw.items()}
        result = analyze(renamed)
        for a, b in zip(result['bounds'], target['bounds']):
            for field in ('training_gap_support', 'full_gap_support_diagnostic', 'status'):
                assert a[field] == b[field]
        controls.append({'index': i, 'raw_sha256': digest(renamed), 'analysis_sha256': digest(result)})
    paths = [corpus_path, HERE / 'PROTOCOL.md', Path(__file__), HERE / 'check.py']
    report = {'schema': 'eyes-base-cycle-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'key_fits': 0, 'language_fits': 0, 'plaintext_equalities_used': 0,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'gates': gates, 'target': target, 'invariance_controls': controls,
              'run_status': 'finished;independent audit pending',
              'scope': 'Commonbase-before-one-top-swap,globally<=30selectors;onlylisted0-cyclelengths excluded;notkeyrecovery.'}
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Excluded 0-cycle lengths:', target['excluded_cycle_lengths'])
    print('Report SHA256:', sha(path))


if __name__ == '__main__':
    main()
