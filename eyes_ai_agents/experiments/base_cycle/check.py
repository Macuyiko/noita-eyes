"""Independent forward-position and backward-source audit for N40."""
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026102840
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cycle_length(f):
    point = f[0]
    length = 1
    while point:
        point = f[point]
        length += 1
        assert length <= len(f)
    return length


def tables(selectors, f, initial):
    positions = [initial.index(card) for card in range(len(f))]
    raw = []
    for h in selectors:
        positions = [f[p] for p in positions]
        selected = positions.index(h)
        old_top = positions.index(0)
        positions[selected], positions[old_top] = positions[old_top], positions[selected]
        raw.append(selected)
    return raw


def inverse(raw, f, initial):
    positions = [initial.index(card) for card in range(len(f))]
    result = []
    for card in raw:
        positions = [f[p] for p in positions]
        h = positions[card]
        old_top = positions.index(0)
        positions[old_top], positions[card] = positions[card], positions[old_top]
        result.append(h)
    return result


def check_events(row, selectors, f):
    r = cycle_length(f)
    records = []
    for t, card in enumerate(row):
        previous = next((u for u in range(t - 1, -1, -1) if row[u] == card), None)
        if previous is None or t - previous > r:
            continue
        d = t - previous
        position = 0
        for _ in range(d):
            position = f[position]
        assert position == selectors[t]
        records.append([previous, t, d, position])
    assert len({e[2] for e in records}) <= len(set(selectors))
    return records


def preflight():
    checksum = hashlib.sha256()
    cases, cells, by_cycle = 0, 0, [0] * 5
    for f in itertools.permutations(range(4)):
        r = cycle_length(f)
        for initial in itertools.permutations(range(4)):
            for selectors in itertools.product(range(4), repeat=5):
                raw = tables(selectors, f, initial)
                assert inverse(raw, f, initial) == list(selectors)
                records = check_events(raw, selectors, f)
                row = [list(f), list(initial), list(selectors), raw, records]
                checksum.update((json.dumps(row, separators=(',', ':')) + '\n').encode())
                cases += 1
                cells += len(records)
                by_cycle[r] += 1
    assert cases == 589824 and all(v == 147456 for v in by_cycle[1:])
    plants = []
    for i in range(16):
        rng = random.Random(SEED + 100 + i)
        initial = rng.sample(range(83), 83)
        if i < 8:
            f = rng.sample(range(83), 83)
        else:
            points = [0] + rng.sample(range(1, 83), 82)
            f = [points[(points.index(p) + 1) % 83] for p in range(83)]
        active = rng.sample([p for p in range(83) if p != f[0]], 30)
        selectors = {name: [rng.choice(active) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
        raw = {name: tables(row, f, initial) for name, row in selectors.items()}
        records = {name: check_events(row, selectors[name], f) for name, row in raw.items()}
        for name, row in raw.items():
            assert inverse(row, f, initial) == selectors[name]
            assert all(a != b for a, b in zip(row, row[1:]))
        gaps = sorted({e[2] for row in records.values() for e in row})
        assert len(gaps) <= 30
        plants.append({'index': i, 'f_sha256': digest(f), 'initial_sha256': digest(initial),
                       'input_sha256': digest(selectors), 'raw_sha256': digest(raw),
                       'eligible_records_sha256': digest(records), 'zero_cycle_length': cycle_length(f),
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
                row = tables(selectors, f, initial)
                events = check_events(row, selectors, f)
                assert events == [[0, d, d, d]]
                assert row[0] == row[-1] and len(set(row[:-1])) == len(row) - 1
                raw[str(d)], records[str(d)] = row, events
            gaps = {e[2] for row in records.values() for e in row}
            assert gaps == set(range(2, k + 2))
            boundaries.append([i, k, digest(initial), digest(raw), digest(records), k > 30])
    return {'tiny_cases': cases, 'tiny_eligible_cells': cells, 'tiny_cases_by_cycle': by_cycle,
            'tiny_records_sha256': checksum.hexdigest(), 'full_plants': plants,
            'boundary_pairs': 8, 'boundary_records_sha256': digest(boundaries)}


def analyze(raw):
    events = []
    for name, row in raw.items():
        for t, card in enumerate(row):
            u = next((i for i in range(t - 1, -1, -1) if row[i] == card), None)
            if u is None:
                continue
            assert card not in row[u + 1:t]
            events.append({'panel': name, 'previous_position': u, 'position': t,
                           'card': card, 'gap': t - u, 'interval': [u, t + 1],
                           'raw_interval': row[u:t + 1]})
    train = [e for e in events if e['position'] < 2 * len(raw[e['panel']]) // 3]
    bounds = []
    for r in range(1, 84):
        gaps = sorted({e['gap'] for e in train if e['gap'] <= r})
        full_gaps = sorted({e['gap'] for e in events if e['gap'] <= r})
        certificate, used = [], set()
        if len(gaps) > 30:
            for event in train:
                if event['gap'] <= r and event['gap'] not in used:
                    certificate.append(event)
                    used.add(event['gap'])
                    if len(certificate) == 31:
                        break
            assert len(certificate) == len({e['gap'] for e in certificate}) == 31
            assert all(e['raw_interval'][0] == e['raw_interval'][-1] for e in certificate)
        bounds.append({'zero_cycle_length': r, 'training_gap_support': gaps,
                       'full_gap_support_diagnostic': full_gaps,
                       'status': 'EXCLUDED_CAP30_CYCLE' if len(gaps) > 30 else 'UNKNOWN_NECESSARY_BOUND',
                       'certificate': certificate})
    return {'cap': 30, 'key': None, 'key_sha256': None, 'events': events,
            'training_repeat_cells': len(train), 'full_repeat_cells': len(events), 'bounds': bounds,
            'excluded_cycle_lengths': [b['zero_cycle_length'] for b in bounds if b['status'] == 'EXCLUDED_CAP30_CYCLE'],
            'unknown_cycle_lengths': [b['zero_cycle_length'] for b in bounds if b['status'] == 'UNKNOWN_NECESSARY_BOUND']}


def main():
    path = ROOT / 'results/base_cycle.json'
    output = ROOT / 'results/base_cycle_audit.json'
    assert not output.exists(), 'Preserve original audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-base-cycle-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036
    assert report['key_fits'] == report['language_fits'] == report['plaintext_equalities_used'] == 0
    assert report['run_status'] == 'finished;independent audit pending'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert report['gates'] == preflight()
    raw = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(raw[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    target = analyze(raw)
    assert report['target'] == target
    assert len(report['invariance_controls']) == 32
    for i, stored in enumerate(report['invariance_controls']):
        rng = random.Random(SEED + 400 + i)
        rename = rng.sample(range(83), 83)
        renamed = {name: [rename[c] for c in row] for name, row in raw.items()}
        result = analyze(renamed)
        assert result['excluded_cycle_lengths'] == target['excluded_cycle_lengths']
        for a, b in zip(result['bounds'], target['bounds']):
            assert a['training_gap_support'] == b['training_gap_support']
            assert a['full_gap_support_diagnostic'] == b['full_gap_support_diagnostic']
        assert stored == {'index': i, 'raw_sha256': digest(renamed), 'analysis_sha256': digest(result)}
    audit = {'schema': 'eyes-base-cycle-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'tiny_cases_verified': 589824,
             'full_mechanical_plants': 16, 'boundary_pairs': 8, 'invariance_controls': 32,
             'source_events_verified': len(target['events']),
             'cycle_certificates_verified': sum(bool(b['certificate']) for b in target['bounds']),
             'excluded_cycle_lengths': target['excluded_cycle_lengths'],
             'unknown_cycle_lengths': target['unknown_cycle_lengths'],
             'scope': 'Onlycommonbase-before-top-swap/cap30/listed0-cyclelengths;notplaintext,key,compatibilityorallbasedecks.'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent positions/orbitpowers/backward-source/gates/32invariance audit')
    print('Excluded:', target['excluded_cycle_lengths'])
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
