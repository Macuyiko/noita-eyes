"""Frozen N32 preflight and eight-plant admission; no language score."""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

import numpy as np
import numba

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus
from experiments.circular_seriation import model
from experiments.circular_seriation import check

SEED = 2026102731
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prefix(raw):
    return {n: row[:len(row) * 2 // 3] for n, row in raw.items()}


def tiny(i):
    rng = random.Random(SEED + i)
    cap = i % 2 + 1
    if i == 0:
        return 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
    if i < 32:
        return cap, {n: [rng.randrange(5) for _ in range(7)] for n in ('A', 'B')}
    q, keys = rng.sample(range(5), 5), [rng.randrange(5) for _ in range(7)]
    inverse = [q.index(p) for p in range(5)]
    return cap, {n: [inverse[(rng.randrange(cap) - k) % 5] for k in keys] for n in ('A', 'B')}


def cycle(i):
    n = 5 if i < 16 else 7
    order = random.Random(SEED + 100 + i).sample(range(n), n)
    return n, {'A': order, 'B': order[1:] + order[:1]}, model.normalize([order.index(c) for c in range(n)])


def plant(i):
    rng = random.Random(SEED + 200 + i)
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83)]
    for _ in range(max(LENGTHS) - 1):
        keys.append((keys[-1] + rng.randrange(30, 54)) % 83)
    plain = {n: [rng.randrange(30) for _ in range(length)] for n, length in zip(NAMES, LENGTHS)}
    inverse = [q.index(p) for p in range(83)]
    raw = {n: [inverse[(p - keys[i]) % 83] for i, p in enumerate(row)] for n, row in plain.items()}
    return q, keys, plain, raw


def preflight():
    report = {'tiny': [], 'cycles': []}
    for i in range(64):
        cap, raw = tiny(i)
        data, sizes, _ = model.arrays(model.columns(raw), 5)
        compatible = 0
        for q in itertools.permutations(range(5)):
            cost = int(model.all_costs(np.array(q), data, sizes, cap).sum())
            exact = check.cost(raw, q, cap)
            assert cost == exact
            allowed = check.phase_table(raw, q, cap)
            assert (cost == 0) == all(allowed)
            compatible += cost == 0
        expected = check.exact(raw, 5, cap)
        assert bool(compatible) == expected
        report['tiny'].append({'cap': cap, 'raw': raw, 'compatible_q_count': compatible,
                               'oracle_sat': expected})
    assert not report['tiny'][0]['oracle_sat']
    for i in range(32):
        n, raw, q = cycle(i)
        fitted = model.fit(raw, n, 2, SEED + 100 + i)
        assert fitted['status'] == 'COMPATIBLE' and fitted['q'] == q
        check.audit_fit(fitted, raw, n, 2, SEED + 100 + i)
        report['cycles'].append({'n': n, 'raw_sha256': digest(raw), 'planted_q': q, 'fit': fitted,
                                 'frozen_difference_sha256': digest([[(q[b] - q[a]) % n for b in range(n)] for a in range(n)])})
    rng = random.Random(SEED + 300)
    comparisons = []
    for i in range(100):
        n = rng.choice((5, 7, 13, 83))
        cap = rng.randrange(1, n)
        raw = {name: [rng.randrange(n) for _ in range(rng.randrange(1, 20))] for name in ('A', 'B', 'C')}
        q = rng.sample(range(n), n)
        data, sizes, incident = model.arrays(model.columns(raw), n)
        costs = model.all_costs(np.array(q), data, sizes, cap)
        assert int(costs.sum()) == check.cost(raw, q, cap)
        assert (int(costs.sum()) == 0) == all(check.phase_table(raw, q, cap))
        for _ in range(10):
            ca, cb = rng.sample(range(n), 2)
            next_q = q.copy()
            next_q[ca], next_q[cb] = next_q[cb], next_q[ca]
            changed = costs.copy()
            for j in range(len(data)):
                if incident[ca, j] or incident[cb, j]:
                    changed[j] = model.column_cost(np.array(next_q), data, sizes, j, cap)
            assert int(changed.sum()) == check.cost(raw, next_q, cap)
            q, costs = next_q, changed
        # An independent unoptimized implementation replays the full counted kernel.
        a, b, u = model.schedule(n, 37, SEED + 300 + i)
        got = model.kernel(np.array(q), data, sizes, incident, cap, a, b, u)
        expected = check.replay(raw, q, cap, a, b, u)
        assert [x.tolist() if isinstance(x, np.ndarray) else x for x in got] == expected
        comparisons.append({'n': n, 'cap': cap, 'raw_sha256': digest(raw), 'key_sha256': digest(q),
                            'replay_sha256': digest(expected)})
    report['random_comparisons'] = comparisons
    # Guaranteed nonzero fixture: triangle cannot fit on a five-wheel at cap2.
    raw = {'A': [0, 1, 2], 'B': [1, 2, 0]}
    fitted = model.fit(raw, 5, 2, SEED + 300, restarts=3, proposals=37, seconds=120)
    assert fitted['status'] == 'UNKNOWN' and fitted['proposals'] == 111
    assert all(x['proposals'] == 37 for x in fitted['restarts'])
    check.audit_fit(fitted, raw, 5, 2, SEED + 300, restarts=3, proposals=37)
    report['budget_fixture'] = fitted
    # Any q with a single-label column is immediately compatible: no proposal.
    raw = {'A': [0]}
    fitted = model.fit(raw, 5, 2, SEED + 300)
    assert fitted['status'] == 'COMPATIBLE' and fitted['proposals'] == 0 and len(fitted['restarts']) == 1
    check.audit_fit(fitted, raw, 5, 2, SEED + 300)
    report['zero_start_fixture'] = fitted
    raw = {'A': list(range(5)), 'B': [1, 2, 3, 4, 0]}
    data, sizes, incident = model.arrays(model.columns(raw), 5)
    values = model.kernel(np.array([1, 0, 2, 3, 4]), data, sizes, incident, 2,
                          np.array([0, 0, 0]), np.array([1, 1, 1]), np.zeros(3))
    expected = check.replay(raw, [1, 0, 2, 3, 4], 2, [0, 0, 0], [1, 1, 1], [0., 0., 0.])
    actual = [x.tolist() if isinstance(x, np.ndarray) else x for x in values]
    assert actual == expected and actual[2] == 1
    report['early_stop_fixture'] = actual
    report['counts'] = {'tiny_oracles': 64, 'tiny_q_checks': 64 * 120, 'cycle_exact_q': 32,
                        'random_penalty_phase': 100, 'swap_cache': 1000, 'kernel_replays': 100,
                        'budget_fixtures': 3}
    check.audit_gates(report)
    return report


def fit_full(raw, seed):
    fit = model.fit(prefix(raw), 83, 30, seed)
    if fit['status'] == 'COMPATIBLE':
        fit['key_sha256'] = digest({'q': fit['q'], 'keystream': fit['keystream']})
        fit['suffix'] = suffix(raw, fit['q'], fit['keystream'])
    return fit


def suffix(raw, q, keys):
    train = prefix(raw)
    counts = [sum(i < len(row) for row in train.values()) for i in range(len(keys))]
    cells = []
    for name in NAMES:
        row = raw[name]
        for i in range(len(train[name]), len(row)):
            known = i < len(keys)
            cells.append({'panel': name, 'position': i, 'status': 'TRAINED_K' if known else 'UNIDENTIFIED_K',
                          'training_panels': counts[i] if known else 0,
                          'member': bool((q[row[i]] + keys[i]) % 83 < 30) if known else None})
    known = [c for c in cells if c['status'] == 'TRAINED_K']
    dense = [c for c in known if c['training_panels'] >= 5]
    assert len(cells) == 348 and len(known) == 131 and len(dense) == 34
    return {'cells': cells, 'with_trained_phase': 131, 'UNIDENTIFIED_K': 217,
            'supported': sum(c['member'] for c in known), 'dense_count': 34,
            'dense_supported': sum(c['member'] for c in dense)}


def main():
    output = ROOT / 'results/circular_seriation.json'
    assert not output.exists(), 'Preserve original N32 evaluated report'
    corpus = load_corpus()
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    gates = preflight()
    print('Preflight passed:', gates['counts'], flush=True)
    report = {'schema': 'eyes-circular-seriation-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'training_symbols': 688, 'suffix_symbols': 348, 'cap': 30,
              'versions': {'python': sys.version, 'numpy': np.__version__, 'numba': numba.__version__},
              'gates': gates, 'full_plants': [], 'controls': [], 'language_fits': 0,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in
                         (ROOT / 'data/corpus.json', ROOT / 'eyes.py', HERE / 'model.py', Path(__file__),
                          HERE / 'check.py', HERE / 'test_engine.py', HERE / 'PROTOCOL.md')},
              'run_status': 'running', 'target_admitted': False}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    for i in range(8):
        q, keys, plain, raw = plant(i)
        assert check.cost(prefix(raw), q, 30) == 0 and all(check.phase_table(prefix(raw), q, 30))
        fitted = fit_full(raw, SEED + 500 + i)
        check.audit_fit(fitted, prefix(raw), 83, 30, SEED + 500 + i, full_raw=raw)
        passed = fitted['status'] == 'COMPATIBLE' and fitted['suffix']['dense_supported'] >= 31
        entry = {'index': i, 'raw_sha256': digest(raw), 'plain_sha256': digest(plain),
                 'planted_q': q, 'planted_keystream': keys,
                 'planted_key_sha256': digest({'q': q, 'keystream': keys}),
                 'normalized_q': model.normalize(q), 'fit': fitted, 'passed': passed}
        if fitted['status'] == 'COMPATIBLE':
            entry['exact_normalized_planted_q'] = fitted['q'] == model.normalize(q)
        report['full_plants'].append(entry)
        save()
        print('Plant', i, fitted['status'], 'cost', fitted['best_cost'], 'proposals', fitted['proposals'],
              'dense', fitted.get('suffix', {}).get('dense_supported'), 'passed', passed, flush=True)
    if not all(x['passed'] for x in report['full_plants']):
        report['run_status'] = 'finished;capability gate incomplete;no target/control fits'
        save()
        print('Capability incomplete; no Noita/control fits', flush=True)
        return
    report['target_admitted'] = True
    report['target'] = fit_full(corpus, SEED + 600)
    save()
    for i in range(16):
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        raw = {n: [permutation[c] for c in row] for n, row in corpus.items()}
        fitted = fit_full(raw, SEED + 700 + i)
        report['controls'].append({'index': i, 'permutation_sha256': digest(permutation),
                                   'raw_sha256': digest(raw), 'fit': fitted})
        save()
    report['run_status'] = 'finished;independent audit pending'
    save()


if __name__ == '__main__':
    main()
