"""Independent circular-deque/phase and artifact audit; imports no optimizer."""
import hashlib
import itertools
import json
import math
import random
import sys
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 2026102731
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def normalize(q):
    n = len(q)
    result = [(x - q[0]) % n for x in q]
    return [(-x) % n for x in result] if result[1] > n // 2 else result


def phase_table(raw, q, cap):
    n = len(q)
    order = sorted(range(n), key=lambda c: q[c])
    windows = []
    for k in range(n):
        wheel = deque(order)
        wheel.rotate(k)
        windows.append(set(list(wheel)[:cap]))
    table = []
    for i in range(max(map(len, raw.values()))):
        col = {row[i] for row in raw.values() if i < len(row)}
        table.append([k for k, window in enumerate(windows) if col <= window])
    return table


def cost(raw, q, cap):
    # Independently enumerate each possible arc start, not largest-gap arithmetic.
    n = len(q)
    total = 0
    for i in range(max(map(len, raw.values()))):
        points = {q[row[i]] for row in raw.values() if i < len(row)}
        shortest = min(1 + max((p - start) % n for p in points) for start in points)
        total += max(0, shortest - cap) ** 2
    return total


def exact(raw, n, cap):
    for order in itertools.permutations(range(n)):
        doubled = order + order
        allowed = [set(doubled[start:start + cap]) for start in range(n)]
        if all(any({row[i] for row in raw.values() if i < len(row)} <= window for window in allowed)
               for i in range(max(map(len, raw.values())))):
            return True
    return False


def centers(raw, q, cap):
    n = len(q)
    table = phase_table(raw, q, cap)
    result = []
    for feasible in table:
        assert feasible
        invalid = [k for k in range(n) if k not in feasible]
        distances = {k: min((min(abs(k - x), n - abs(k - x)) for x in invalid), default=n)
                     for k in feasible}
        result.append(min(feasible, key=lambda k: (-distances[k], k)))
    return result


def schedule(n, count, seed):
    state = np.random.RandomState(seed)
    kinds = state.uniform(size=count)
    first = state.randint(0, n, count)
    signs = state.randint(0, 2, count)
    offsets = state.randint(1, n, count)
    other = np.array([(int(x) + (-1 if s == 0 else 1) if kind < .85 else int(x) + int(offset)) % n
                      for x, s, kind, offset in zip(first, signs, kinds, offsets)], dtype=np.int64)
    uniforms = state.uniform(size=count)
    return first.astype(np.int64), other, uniforms


def restart_start(hint, seed, index):
    q = hint.copy()
    if index:
        rng = random.Random(seed)
        wheel = sorted(range(len(q)), key=q.__getitem__)
        for _ in range(16):
            x = rng.randrange(len(q))
            y = (x + rng.choice((-1, 1))) % len(q)
            wheel[x], wheel[y] = wheel[y], wheel[x]
        q = [wheel.index(c) for c in range(len(q))]
    return q


def replay(raw, start, cap, first, other, uniforms):
    """Slow, no-cache Metropolis replay for fixed pre-fit test schedules."""
    q = list(start)
    current = cost(raw, q, cap)
    best, best_cost = q.copy(), current
    count = accepted = best_at = 0
    if current:
        for j, (a, b, u) in enumerate(zip(first, other, uniforms)):
            ca, cb = q.index(int(a)), q.index(int(b))
            candidate = q.copy()
            candidate[ca], candidate[cb] = candidate[cb], candidate[ca]
            next_cost = cost(raw, candidate, cap)
            delta = next_cost - current
            temperature = 10 * (.001 ** (j / max(1, len(first) - 1)))
            count += 1
            if delta <= 0 or u < math.exp(-delta / temperature):
                accepted += 1
                q, current = candidate, next_cost
                if current < best_cost:
                    best, best_cost, best_at = q.copy(), current, count
                if current == 0:
                    break
    return [best, best_cost, count, accepted, best_at, q, current]


def hint_audit(hint, raw, n):
    weights = np.full((n, n), .01)
    for i in range(max(map(len, raw.values()))):
        col = {row[i] for row in raw.values() if i < len(row)}
        for a in sorted(col):
            for b in sorted(col):
                if a != b:
                    weights[a, b] += 1.
    d = np.sum(weights, axis=1)
    matrix = weights / np.sqrt(d[:, None] * d[None, :])
    assert hashlib.sha256(matrix.astype('<f8').tobytes()).hexdigest() == hint['matrix_sha256']
    values = np.linalg.eigvalsh(matrix)
    assert np.allclose(values, hint['eigenvalues'], atol=1e-8)
    x, y = [np.array(v) for v in hint['vectors']]
    for vec, eigenvalue in zip((x, y), values[[-2, -3]]):
        assert abs(np.linalg.norm(vec) - 1) < 1e-7
        assert np.max(np.abs(matrix @ vec - eigenvalue * vec)) < 1e-7
    assert abs(x @ y) < 1e-7
    order = sorted(range(n), key=lambda c: (math.atan2(y[c], x[c]), c))
    assert hint['q'] == normalize([order.index(c) for c in range(n)])


def suffix(raw, q, keys):
    training = prefix(raw)
    width = max(map(len, training.values()))
    assert len(keys) == width
    wheel_order = sorted(range(83), key=q.__getitem__)
    allowed = []
    for k in keys:
        wheel = deque(wheel_order)
        wheel.rotate(k)
        allowed.append(set(list(wheel)[:30]))
    cells = []
    for name in NAMES:
        for i, value in enumerate(raw[name]):
            if i < len(training[name]):
                continue
            known = i < width
            cells.append({'panel': name, 'position': i, 'status': 'TRAINED_K' if known else 'UNIDENTIFIED_K',
                          'training_panels': sum(i < len(row) for row in training.values()) if known else 0,
                          'member': value in allowed[i] if known else None})
    known = [cell for cell in cells if cell['status'] == 'TRAINED_K']
    dense = [cell for cell in known if cell['training_panels'] >= 5]
    assert len(known) == 131 and len(cells) == 348 and len(dense) == 34
    return {'cells': cells, 'with_trained_phase': 131, 'UNIDENTIFIED_K': 217,
            'supported': sum(cell['member'] for cell in known), 'dense_count': 34,
            'dense_supported': sum(cell['member'] for cell in dense)}


def audit_fit(fit, raw, n, cap, seed, restarts=8, proposals=50000, full_raw=None):
    assert fit['seed'] == seed and fit['restart_limit'] == restarts
    assert fit['proposal_limit_per_restart'] == proposals and fit['safety_seconds_before_restart'] == 120
    hint_audit(fit['hint'], raw, n)
    records = fit['restarts']
    assert 1 <= len(records) <= restarts
    for r, entry in enumerate(records):
        rs = seed + 1000 * r
        assert entry['index'] == r and entry['seed'] == rs
        assert 0 <= entry['started_seconds'] < 120
        start = restart_start(fit['hint']['q'], rs, r)
        assert entry['start_q'] == start and entry['start_cost'] == cost(raw, start, cap)
        a, b, u = schedule(n, proposals, rs)
        schedule_hash = hashlib.sha256(a.astype('<i8').tobytes() + b.astype('<i8').tobytes() + u.astype('<f8').tobytes()).hexdigest()
        assert entry['schedule_sha256'] == schedule_hash
        assert all(a != b) and len(a) == proposals
        for label in ('best_q', 'final_q'):
            q = entry[label]
            assert sorted(q) == list(range(n)) and q == normalize(q)
            assert cost(raw, q, cap) == entry[label.replace('_q', '_cost')]
        assert 0 <= entry['best_at'] <= entry['proposals'] <= proposals
        assert 0 <= entry['accepted'] <= entry['proposals']
        assert entry['best_cost'] <= min(entry['start_cost'], entry['final_cost'])
        if entry['start_cost'] == 0:
            assert entry['proposals'] == entry['accepted'] == entry['best_at'] == 0
        elif entry['best_cost'] == 0:
            assert entry['best_at'] == entry['proposals'] > 0
        else:
            assert entry['proposals'] == proposals
        if r < len(records) - 1:
            assert entry['best_cost'] > 0
        if proposals <= 37 or n <= 7:
            expected = replay(raw, start, cap, a, b, u)
            assert normalize(expected[0]) == entry['best_q'] and expected[1:5] == [entry[k] for k in ('best_cost', 'proposals', 'accepted', 'best_at')]
            assert normalize(expected[5]) == entry['final_q'] and expected[6] == entry['final_cost']
    best = min(records, key=lambda e: e['best_cost'])
    assert fit['best_cost'] == best['best_cost'] and fit['best_q'] == best['best_q']
    assert fit['proposals'] == sum(e['proposals'] for e in records) <= restarts * proposals
    if best['best_cost']:
        assert fit['status'] == 'UNKNOWN' and 'q' not in fit and 'keystream' not in fit and 'suffix' not in fit
        assert len(records) == restarts or fit['wall_seconds'] >= 120
        return {'status': 'UNKNOWN_RETAINED', 'proposals': fit['proposals'], 'best_cost': best['best_cost']}
    assert fit['status'] == 'COMPATIBLE' and fit['q'] == best['best_q']
    assert fit['keystream'] == centers(raw, fit['q'], cap)
    assert all(phase_table(raw, fit['q'], cap))
    if full_raw is not None:
        assert fit['key_sha256'] == digest({'q': fit['q'], 'keystream': fit['keystream']})
        assert fit['suffix'] == suffix(full_raw, fit['q'], fit['keystream'])
    return {'status': 'COMPATIBILITY_ONLY_VERIFIED', 'proposals': fit['proposals'],
            'dense_supported': fit.get('suffix', {}).get('dense_supported')}


def tiny(i):
    rng = random.Random(SEED + i)
    cap = i % 2 + 1
    if i == 0:
        return 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
    if i < 32:
        return cap, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    q, phases = rng.sample(range(5), 5), [rng.randrange(5) for _ in range(7)]
    wheel = sorted(range(5), key=q.__getitem__)
    raw = {}
    for name in ('A', 'B'):
        row = []
        for phase in phases:
            shifted = deque(wheel)
            shifted.rotate(phase)
            row.append(shifted[rng.randrange(cap)])
        raw[name] = row
    return cap, raw


def audit_gates(gates):
    assert len(gates['tiny']) == 64 and len(gates['cycles']) == 32 and len(gates['random_comparisons']) == 100
    for i, entry in enumerate(gates['tiny']):
        cap, raw = tiny(i)
        assert entry['cap'] == cap and entry['raw'] == raw
        count = sum(all(phase_table(raw, q, cap)) for q in itertools.permutations(range(5)))
        assert entry['compatible_q_count'] == count and entry['oracle_sat'] == exact(raw, 5, cap) == bool(count)
    for i, entry in enumerate(gates['cycles']):
        n = 5 if i < 16 else 7
        wheel = random.Random(SEED + 100 + i).sample(range(n), n)
        raw = {'A': wheel, 'B': wheel[1:] + wheel[:1]}
        q = normalize([wheel.index(c) for c in range(n)])
        assert entry['n'] == n and entry['raw_sha256'] == digest(raw) and entry['planted_q'] == q
        audit_fit(entry['fit'], raw, n, 2, SEED + 100 + i)
        assert entry['fit']['q'] == q
        assert entry['frozen_difference_sha256'] == digest([[(q[b] - q[a]) % n for b in range(n)] for a in range(n)])
    rng = random.Random(SEED + 300)
    for i, entry in enumerate(gates['random_comparisons']):
        n = rng.choice((5, 7, 13, 83))
        cap = rng.randrange(1, n)
        raw = {name: [rng.randrange(n) for _ in range(rng.randrange(1, 20))] for name in ('A', 'B', 'C')}
        q = rng.sample(range(n), n)
        for _ in range(10):
            a, b = rng.sample(range(n), 2)
            q[a], q[b] = q[b], q[a]
        result = replay(raw, q, cap, *schedule(n, 37, SEED + 300 + i))
        assert entry == {'n': n, 'cap': cap, 'raw_sha256': digest(raw), 'key_sha256': digest(q),
                         'replay_sha256': digest(result)}
    audit_fit(gates['budget_fixture'], {'A': [0, 1, 2], 'B': [1, 2, 0]}, 5, 2, SEED + 300, restarts=3, proposals=37)
    assert gates['budget_fixture']['proposals'] == 111
    audit_fit(gates['zero_start_fixture'], {'A': [0]}, 5, 2, SEED + 300)
    assert gates['zero_start_fixture']['proposals'] == 0
    fixture = gates['early_stop_fixture']
    raw = {'A': list(range(5)), 'B': [1, 2, 3, 4, 0]}
    expected = replay(raw, [1, 0, 2, 3, 4], 2, [0, 0, 0], [1, 1, 1], [0., 0., 0.])
    assert fixture == expected and fixture[2] == 1
    assert gates['counts'] == {'tiny_oracles': 64, 'tiny_q_checks': 7680, 'cycle_exact_q': 32,
                               'random_penalty_phase': 100, 'swap_cache': 1000, 'kernel_replays': 100,
                               'budget_fixtures': 3}
    return gates['counts']


def plant(i):
    rng = random.Random(SEED + 200 + i)
    q = rng.sample(range(83), 83)
    phases = [rng.randrange(83)]
    for _ in range(max(LENGTHS) - 1):
        phases.append((phases[-1] + rng.randrange(30, 54)) % 83)
    plain = {name: [rng.randrange(30) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
    wheel = sorted(range(83), key=q.__getitem__)
    shifted = []
    for k in phases:
        w = deque(wheel)
        w.rotate(k)
        shifted.append(w)
    raw = {name: [shifted[i][p] for i, p in enumerate(row)] for name, row in plain.items()}
    return q, phases, plain, raw


def main():
    path = ROOT / 'results/circular_seriation.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-circular-seriation-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_symbols'] == 688 and report['suffix_symbols'] == 348
    assert report['cap'] == 30 and report['language_fits'] == 0
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    audit = {'schema': 'eyes-circular-seriation-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'gates': audit_gates(report['gates']),
             'full_plants': [], 'target_admitted': report['target_admitted'],
             'boundary': 'Compatibility only, not historical key or plaintext; UNKNOWN is not excluded.'}
    assert len(report['full_plants']) == 8
    for i, entry in enumerate(report['full_plants']):
        q, keys, plain, raw = plant(i)
        assert entry['index'] == i and entry['planted_q'] == q and entry['planted_keystream'] == keys
        assert entry['raw_sha256'] == digest(raw) and entry['plain_sha256'] == digest(plain)
        assert entry['planted_key_sha256'] == digest({'q': q, 'keystream': keys})
        assert entry['normalized_q'] == normalize(q)
        assert sorted(set(sum(raw.values(), []))) == list(range(83))
        assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
        assert cost(prefix(raw), q, 30) == 0
        # Verify the literal source phase, not merely existence of some compatible phase.
        assert all(keys[j] in allowed for j, allowed in enumerate(phase_table(prefix(raw), q, 30)))
        checked = audit_fit(entry['fit'], prefix(raw), 83, 30, SEED + 500 + i, full_raw=raw)
        passed = entry['fit']['status'] == 'COMPATIBLE' and entry['fit']['suffix']['dense_supported'] >= 31
        assert entry['passed'] == passed
        if entry['fit']['status'] == 'COMPATIBLE':
            assert entry['exact_normalized_planted_q'] == (entry['fit']['q'] == normalize(q))
        audit['full_plants'].append(checked)
    admitted = all(e['passed'] for e in report['full_plants'])
    assert report['target_admitted'] == admitted
    if admitted:
        assert len(report['controls']) == 16 and report['run_status'] == 'finished;independent audit pending'
        audit['target'] = audit_fit(report['target'], prefix(corpus), 83, 30, SEED + 600, full_raw=corpus)
        audit['controls'] = []
        for i, entry in enumerate(report['controls']):
            permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
            raw = {name: [permutation[c] for c in row] for name, row in corpus.items()}
            assert entry['index'] == i and entry['permutation_sha256'] == digest(permutation)
            assert entry['raw_sha256'] == digest(raw)
            audit['controls'].append(audit_fit(entry['fit'], prefix(raw), 83, 30, SEED + 700 + i, full_raw=raw))
    else:
        assert 'target' not in report and report['controls'] == []
        assert report['run_status'] == 'finished;capability gate incomplete;no target/control fits'
    audit['total_full_fit_proposals'] = sum(f['proposals'] for f in audit['full_plants'])
    if admitted:
        audit['total_full_fit_proposals'] += audit['target']['proposals'] + sum(f['proposals'] for f in audit['controls'])
    assert audit['total_full_fit_proposals'] <= 10000000
    out = ROOT / 'results/circular_seriation_audit.json'
    out.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('Full plants:', audit['full_plants'])
    print('Target admitted:', admitted, '; total proposals:', audit['total_full_fit_proposals'])
    print('Audit SHA256:', sha(out))


if __name__ == '__main__':
    main()
