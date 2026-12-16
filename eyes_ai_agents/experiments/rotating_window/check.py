"""Independent physical-wheel domains, certificate checks and planted replay."""
import hashlib
import itertools
import json
import random
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102726


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def physical(plain_or_raw, q, step, encode=False):
    order = sorted(range(len(q)), key=q.__getitem__)
    output = {}
    for name, row in plain_or_raw.items():
        wheel, decoded = deque(order), []
        for value in row:
            decoded.append(wheel[value] if encode else wheel.index(value))
            wheel.rotate(step)
        output[name] = decoded
    return output


def independent_domains(raw, n, cap, step):
    wheel = deque(range(n))
    windows = []
    for _ in range(n):
        windows.append(set(list(wheel)[:cap]))
        wheel.rotate(step)
    possibilities = []
    for c in range(n):
        possible = set(range(n))
        for row in raw.values():
            for position, value in enumerate(row):
                if value == c:
                    possible &= windows[position % n]
        possibilities.append(sorted(possible))
    return possibilities


def audit_fit(fitted, raw, n, cap, step):
    assert fitted['step'] == step
    domains = independent_domains(raw, n, cap, step)
    assert digest(domains) == fitted['domains_sha256']
    if fitted['status'] == 'COMPATIBLE':
        q = fitted['q']
        assert sorted(q) == list(range(n)) and digest(q) == fitted['key_sha256']
        assert all(q[c] in domains[c] for c in range(n))
        assert all(x < cap for row in physical(raw, q, step).values() for x in row)
    else:
        assert fitted['status'] == 'EXCLUDED' and 'q' not in fitted
        certificate = fitted['certificate']
        labels = certificate['labels']
        assert labels == sorted(set(labels)) and labels and all(0 <= c < n for c in labels)
        neighbors = sorted({p for c in labels for p in domains[c]})
        assert neighbors == certificate['neighbors'] and len(neighbors) < len(labels)
        if certificate['kind'] == 'EMPTY_DOMAIN':
            assert len(labels) == 1 and neighbors == []
        else:
            assert certificate['kind'] == 'HALL'
    return domains


def prefix(raw):
    return {name: row[:len(row) * 2 // 3] for name, row in raw.items()}


def suffix_coverage(raw, q, step, cap):
    decoded = physical(raw, q, step)
    suffix = [x for row in decoded.values() for x in row[len(row) * 2 // 3:]]
    return {'supported': sum(x < cap for x in suffix), 'total': len(suffix)}


def audit_gates(gates, lengths):
    assert len(gates['tiny']) == 64 and len(gates['rich']) == 32 and len(gates['full']) == 16
    rng = random.Random(SEED)
    for i, record in enumerate(gates['tiny']):
        cap, step = i % 4 + 1, i // 4 % 5
        if i < 32:
            raw = {name: [rng.randrange(5) for _ in range(8)] for name in ('A', 'B')}
        else:
            q = rng.sample(range(5), 5)
            plain = {name: [rng.randrange(cap) for _ in range(8)] for name in ('A', 'B')}
            raw = physical(plain, q, step, encode=True)
        assert record['n'] == 5 and record['cap'] == cap and record['raw'] == raw
        count = sum(all(x < cap for row in physical(raw, q, step).values() for x in row)
                    for q in itertools.permutations(range(5)))
        assert count == record['oracle_count']
        assert bool(count) == (record['fit']['status'] == 'COMPATIBLE')
        audit_fit(record['fit'], raw, 5, cap, step)
    recovered_suffix = 0
    for i, record in enumerate(gates['rich']):
        n, cap = (7, 3) if i < 16 else (11, 4)
        rng = random.Random(SEED + 100 + i)
        q, step = rng.sample(range(n), n), rng.randrange(1, n)
        plain = {str(p): [p] * (2 * n) + [rng.randrange(cap) for _ in range(n)] for p in range(cap)}
        raw = physical(plain, q, step, encode=True)
        assert record['n'] == n and record['cap'] == cap and record['step'] == step and record['q'] == q
        assert digest(raw) == record['raw_sha256'] and digest(plain) == record['plain_sha256']
        domains = audit_fit(record['fit'], prefix(raw), n, cap, step)
        assert domains == [[x] for x in q] and record['fit']['q'] == q
        assert physical(raw, record['fit']['q'], step) == plain
        coverage = suffix_coverage(raw, record['fit']['q'], step, cap)
        assert coverage == record['suffix'] and coverage['supported'] == coverage['total']
        recovered_suffix += coverage['total']
    for i, record in enumerate(gates['full']):
        cap, step = (26, 40) if i < 8 else (41, 41)
        rng = random.Random(SEED + 200 + i)
        q = rng.sample(range(83), 83)
        plain = {name: [rng.randrange(cap) for _ in range(lengths[name])] for name in NAMES}
        raw = physical(plain, q, step, encode=True)
        assert record['cap'] == cap and record['step'] == step and record['q'] == q
        assert digest(q) == record['planted_key_sha256']
        assert digest(raw) == record['raw_sha256'] and digest(plain) == record['plain_sha256']
        assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
        assert physical(raw, q, step) == plain
        domains = audit_fit(record['fit'], prefix(raw), 83, cap, step)
        assert all(q[c] in domains[c] for c in range(83))
        assert record['fit']['status'] == 'COMPATIBLE'
        assert record['suffix'] == suffix_coverage(raw, record['fit']['q'], step, cap)
        assert record['exact_planted_q'] == (record['fit']['q'] == q)
    return {'tiny_cases': 64, 'rich_exact_q_recoveries': 32, 'rich_exact_suffix_cells': recovered_suffix,
            'full_size_compatibility_gates': 16}


def main():
    path = ROOT / 'results/rotating_window.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-rotating-window-exact-v1' and report['seed'] == SEED
    assert report['run_status'] == 'finished;independent audit pending'
    assert report['n'] == 83 and report['cap'] == 41
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_symbols'] == 688 and report['suffix_symbols'] == 348
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    receipt = json.loads((HERE / 'resources/receipt.json').read_text())
    assert receipt['commit'] == '359a5162d76bbc51f8fc5cc30e777eb16a829091'
    for name, record in receipt['files'].items():
        assert file_hash(HERE / 'resources' / name) == record['sha256']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())
    assert corpus['schema'] == 'eyes-full-ciphertext-v1'
    raw = corpus['full']
    assert tuple(len(raw[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert report['lengths'] == dict(zip(NAMES, LENGTHS))
    audit = {'schema': 'eyes-rotating-window-independent-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)), 'gates': audit_gates(report['gates'], report['lengths']),
             'target_exclusions': 0, 'control_checks': 0,
             'boundary': 'Only arbitrary shared83wheel/fixedstep/sharedphase/contiguousL<=41;not solution or general cipher exclusion.'}
    assert len(report['target']) == 83 and len(report['controls']) == 16
    for step, fitted in enumerate(report['target']):
        audit_fit(fitted, prefix(raw), 83, 41, step)
        audit['target_exclusions'] += fitted['status'] == 'EXCLUDED'
        if fitted['status'] == 'COMPATIBLE':
            assert fitted['suffix'] == suffix_coverage(raw, fitted['q'], step, 41)
    for i, control in enumerate(report['controls']):
        assert control['index'] == i and len(control['fits']) == 83
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        modified = {name: [permutation[c] for c in raw[name]] for name in NAMES}
        assert control['permutation_sha256'] == digest(permutation) and control['raw_sha256'] == digest(modified)
        for step, fitted in enumerate(control['fits']):
            audit_fit(fitted, prefix(modified), 83, 41, step)
            assert fitted['status'] == report['target'][step]['status']
            if fitted['status'] == 'COMPATIBLE':
                assert fitted['suffix'] == suffix_coverage(modified, fitted['q'], step, 41)
            audit['control_checks'] += 1
    output = ROOT / 'results/rotating_window_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
