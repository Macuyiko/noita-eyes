"""Independent N36 physical-wheel/count/score/source and result audit."""
import hashlib
import itertools
import json
import math
import random
import unicodedata
from collections import Counter, deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 2026102836
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalize(q):
    n = len(q)
    origin = q[0]
    return [((x - origin) * pow((q[1] - origin) % n, -1, n)) % n for x in q]


def wheel_decode(raw, q):
    n = len(q)
    assert sorted(q) == list(range(n))
    order = sorted(range(n), key=q.__getitem__)
    output = {}
    for name, row in raw.items():
        previous, decoded = 0, []
        for c in row:
            wheel = deque(order)
            wheel.rotate(-order.index(previous))
            decoded.append(wheel.index(c))
            previous = c
        output[name] = decoded
    return output


def histogram(raw, q):
    values = wheel_decode(raw, q)
    counts = Counter(c for row in values.values() for c in row)
    return [counts[d] for d in range(len(q))]


def score(counts):
    # Fixed ascending-bin summation, matching the stated floating objective.
    value = 0.
    for count in counts[1:]:
        value += count * math.log(count) if count else 0.
    return value


def oracle(raw, n, cap):
    counts = []
    for rest in itertools.permutations(range(2, n)):
        q = [0, 1] + list(rest)
        h = histogram(raw, q)
        if h[0] == 0:
            counts.append(h)
    if not counts:
        return {'normalized_keys_examined': math.factorial(n - 2), 'nonzero_feasible': False,
                'support_cap_feasible': False, 'minimum_support': None,
                'maximum_product': None, 'maximum_score': None}
    # Exact integer comparison of exp(S), not numerical ranking of tied scores.
    products = [math.prod(c ** c for c in h[1:] if c) for h in counts]
    support = min(sum(c > 0 for c in h[1:]) for h in counts)
    return {'normalized_keys_examined': math.factorial(n - 2), 'nonzero_feasible': True,
            'support_cap_feasible': support <= cap, 'minimum_support': support,
            'maximum_product': str(max(products)), 'maximum_score': math.log(max(products))}


def start_key(n, seed):
    return [0, 1] + random.Random(seed).sample(list(range(2, n)), n - 2)


def schedule(n, count, seed):
    state = np.random.RandomState(seed)
    first = state.randint(0, n - 2, count).astype(np.int64) + 2
    shifts = state.randint(1, n - 2, count)
    second = np.array([2 + (int(a) - 2 + int(k)) % (n - 2) for a, k in zip(first, shifts)], dtype=np.int64)
    return first, second, state.uniform(size=count)


def replay(raw, start, first, second, uniforms, with_trace=False):
    q = list(start)
    counts = histogram(raw, q)
    current = score(counts)
    best_q, best = q.copy(), current
    accepted = used = 0
    trace = {'q': [], 'histograms': [], 'scores': [], 'accepted': []}
    for j, (a, b, uniform) in enumerate(zip(first, second, uniforms)):
        a, b = int(a), int(b)
        candidate = q.copy()
        candidate[a], candidate[b] = candidate[b], candidate[a]
        proposed = histogram(raw, candidate)
        value = score(proposed)
        temperature = 10 * ((.05 / 10) ** (j / max(1, len(first) - 1)))
        take = value >= current or uniform < math.exp((value - current) / temperature)
        used += 1
        if take:
            accepted += 1
            q, counts, current = candidate, proposed, value
            if current > best:
                best_q, best = q.copy(), current
        if with_trace:
            trace['q'].append(q.copy())
            trace['histograms'].append(counts.copy())
            trace['scores'].append(current)
            trace['accepted'].append(bool(take))
    result = [best_q, best, accepted, used, q, current]
    return (result, trace) if with_trace else result


def audit_fit(fit, raw, n, seed, restarts=8, proposals=250000):
    assert fit['seed'] == seed and fit['restart_limit'] == restarts
    assert fit['proposal_limit_per_restart'] == proposals and fit['safety_seconds_before_restart'] == 600
    records = fit['restarts']
    assert len(records) <= restarts
    for r, record in enumerate(records):
        rs = seed + 1000 * r
        assert record['index'] == r and record['seed'] == rs and 0 <= record['started_seconds'] < 600
        start = start_key(n, rs)
        assert record['start_q'] == start
        a, b, u = schedule(n, proposals, rs)
        assert all(a != b) and min(a) >= 2 and max(a) < n and min(b) >= 2 and max(b) < n
        assert record['schedule_sha256'] == hashlib.sha256(a.astype('<i8').tobytes() + b.astype('<i8').tobytes() + u.astype('<f8').tobytes()).hexdigest()
        assert record['proposals'] == proposals and 0 <= record['accepted'] <= proposals
        for key_name, score_name in (('q', 'score'), ('final_q', 'final_score')):
            q = record[key_name]
            assert sorted(q) == list(range(n)) and q[:2] == [0, 1]
            h = histogram(raw, q)
            assert h[0] == 0
            assert math.isclose(score(h), record[score_name], abs_tol=1e-8)
        assert record['score'] >= record['final_score'] - 1e-8
        assert record['score'] >= score(histogram(raw, start)) - 1e-8
        if proposals <= 1000:
            expected = replay(raw, start, a, b, u)
            assert expected[0] == record['q'] and expected[4] == record['final_q']
            assert expected[2:4] == [record['accepted'], record['proposals']]
            assert math.isclose(expected[1], record['score'], abs_tol=1e-8)
    if fit['status'] == 'UNKNOWN_TIMEOUT':
        assert fit['wall_seconds'] >= 600 and len(records) < restarts and 'q' not in fit
        return {'status': 'UNKNOWN_TIMEOUT_RETAINED', 'proposals': sum(r['proposals'] for r in records)}
    assert fit['status'] == 'HEURISTIC_CANDIDATE' and len(records) == restarts
    best = max(range(restarts), key=lambda r: records[r]['score'])
    assert fit['selected_restart'] == best and fit['q'] == records[best]['q'] and fit['score'] == records[best]['score']
    assert fit['q_sha256'] == digest(fit['q'])
    assert fit['proposals'] == restarts * proposals
    return {'status': 'FROZEN_KEY_SCORE_VERIFIED', 'proposals': fit['proposals']}


def tiny(i):
    state = random.Random(SEED + 10000 + i)
    cap = i % 4 + 1
    if i == 0:
        return 2, {'A': [0]}
    if i == 1:
        return 2, {'A': [1, 2, 3, 4, 0, 2, 4, 1, 3, 0, 3, 1, 4, 2, 0, 4, 3, 2, 1, 0]}
    if i < 32:
        raw = {}
        for name in ('A', 'B'):
            previous, row = 0, []
            for _ in range(12):
                value = state.choice([x for x in range(5) if x != previous])
                row.append(value)
                previous = value
            raw[name] = row
        return cap, raw
    q = [0] + state.sample(range(1, 5), 4)
    increments = state.sample(range(1, 5), cap)
    order = sorted(range(5), key=q.__getitem__)
    raw = {}
    for name in ('A', 'B'):
        previous, row = 0, []
        for _ in range(12):
            wheel = deque(order)
            wheel.rotate(-order.index(previous))
            previous = wheel[state.choice(increments)]
            row.append(previous)
        raw[name] = row
    return cap, raw


def fixture(seed, n=83):
    state = random.Random(seed)
    raw = {}
    for j, name in enumerate(('A', 'B', 'C')):
        previous, row = 0, []
        for _ in range(18 + j):
            value = state.choice([x for x in range(n) if x != previous])
            row.append(value)
            previous = value
        raw[name] = row
    return raw, start_key(n, seed)


def audit_gates(gates):
    assert len(gates['tiny']) == 64 and len(gates['short_replays']) == 32
    for i, entry in enumerate(gates['tiny']):
        cap, raw = tiny(i)
        assert entry['index'] == i and entry['cap'] == cap and entry['raw'] == raw
        expected = oracle(raw, 5, cap)
        assert entry['oracle'] == expected
        if i == 0:
            assert expected['nonzero_feasible'] is False and entry['fit_status'] == 'INFEASIBLE_NONZERO_INCREMENT_SELF_LOOP'
        else:
            audit_fit(entry['fit'], raw, 5, SEED + 10000 + i, restarts=3, proposals=1000)
            assert math.isclose(entry['fit']['score'], expected['maximum_score'], abs_tol=1e-8)
            if i == 1:
                assert expected['minimum_support'] == 4 and expected['support_cap_feasible'] is False
    raw, q = fixture(SEED + 20000)
    expected, trace = replay(raw, q, *schedule(83, 1000, SEED + 20000), with_trace=True)
    entry = gates['cache_trace']
    assert entry == {'raw_sha256': digest(raw), 'start_q': q,
                     'trace_sha256': digest({k: trace[k] for k in ('q', 'histograms', 'accepted')}),
                     'proposals': 1000, 'accepted': expected[2], 'rejected': 1000 - expected[2]}
    assert 0 < expected[2] < 1000
    for i, entry in enumerate(gates['short_replays']):
        n = (5, 7, 83)[i % 3]
        seed = SEED + 30000 + i
        raw, q = fixture(seed, n)
        result = replay(raw, q, *schedule(n, 37, seed))
        assert entry['index'] == i and entry['n'] == n and entry['raw_sha256'] == digest(raw) and entry['start_q'] == q
        stored = entry['result']
        assert stored[0] == result[0] and stored[4] == result[4] and stored[2:4] == result[2:4]
        assert math.isclose(stored[1], result[1], abs_tol=1e-8) and math.isclose(stored[5], result[5], abs_tol=1e-8)
    raw, _ = fixture(SEED + 20000)
    audit_fit(gates['budget_fixture'], raw, 83, SEED + 20000, restarts=3, proposals=37)
    assert gates['budget_fixture']['proposals'] == 111
    assert gates['counts'] == {'tiny_graphs': 64, 'exhaustive_normalized_q': 384,
                               'swap_cache_states': 1000, 'short_independent_replays': 32, 'budget_fixtures': 1}
    return gates['counts']


def resource():
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    text = path.read_bytes().decode('utf-8-sig')
    lines = text.splitlines(keepends=True)
    first = next(i for i, row in enumerate(lines) if row.startswith('*** START OF ')) + 1
    last = next(i for i, row in enumerate(lines) if row.startswith('*** END OF '))
    body = unicodedata.normalize('NFC', ''.join(lines[first:last])).lower()
    body = ''.join(c for c in body if c in 'abcdefghijklmnopqrstuvwxyz')
    assert hashlib.sha256(body.encode()).hexdigest() == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    return [ord(c) - 97 for c in body]


def plant(i, values):
    offset = 302023 + 75000 + 5000 * i
    passage = values[offset:offset + 1036]
    assert len(passage) == 1036
    plain, at = {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name], at = passage[at:at + n], at + n
    state = random.Random(SEED + 100 + i)
    q = [0] + state.sample(range(1, 83), 82)
    increments = state.sample(range(1, 83), 26)
    order = sorted(range(83), key=q.__getitem__)
    raw = {}
    for name in NAMES:
        previous, row = 0, []
        for letter in plain[name]:
            wheel = deque(order)
            wheel.rotate(-order.index(previous))
            previous = wheel[increments[letter]]
            row.append(previous)
        raw[name] = row
    return offset, plain, q, increments, raw


def mechanical(raw, q, increments, plain):
    codes = wheel_decode(raw, q)
    assert all(codes[name] == [increments[c] for c in plain[name]] for name in raw)
    assert len(set(increments)) == len(increments) == 26 and min(increments) >= 1 and max(increments) <= 82
    assert all(a != b for row in raw.values() for a, b in zip(row, row[1:]))
    assert all(row[0] != 0 for row in raw.values())


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def split_stats(raw, q):
    decoded = wheel_decode(raw, q)
    first, second = {}, {}
    for name, row in decoded.items():
        cut = 2 * len(row) // 3
        first[name], second[name] = row[:cut], row[cut:]
    def stats(rows):
        counts = Counter(c for row in rows.values() for c in row)
        h = [counts[d] for d in range(len(q))]
        return {'histogram': h, 'support': [d for d in range(len(q)) if counts[d]], 'score': score(h), 'cells': sum(h)}
    training, suffix = stats(first), stats(second)
    supported = sum(c in training['support'] for row in second.values() for c in row)
    return {'training': training, 'suffix': suffix, 'suffix_supported': supported,
            'suffix_membership': supported / suffix['cells'], 'codes_sha256': digest(decoded)}


def check_stats(left, right):
    for part in ('training', 'suffix'):
        for field in ('histogram', 'support', 'cells'):
            assert left[part][field] == right[part][field]
        assert math.isclose(left[part]['score'], right[part]['score'], abs_tol=1e-8)
    for field in ('suffix_supported', 'suffix_membership', 'codes_sha256'):
        assert left[field] == right[field]


def main():
    path = ROOT / 'results/increment_entropy.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-increment-entropy-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['training_symbols'] == 688 and report['suffix_symbols'] == 348
    assert report['target_key_fits'] == report['control_fits'] == report['language_fits'] == 0
    assert report['translation_authorized'] is False and report['run_status'] == 'finished;synthetic-only;independent audit pending'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    values = resource()
    audit = {'schema': 'eyes-increment-entropy-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'gates': audit_gates(report['gates']), 'full_plants': [], 'total_proposals': 0,
             'scope': 'Synthetic supplied-plaintext diagnostics for structural qrecovery only; no Noita/language/translation fit.'}
    assert len(report['full_plants']) == 8
    for i, entry in enumerate(report['full_plants']):
        offset, plain, q, increments, raw = plant(i, values)
        assert entry['index'] == i and entry['offset'] == offset
        assert entry['planted_q'] == q and entry['planted_increments'] == increments
        assert entry['planted_key_sha256'] == digest({'q': q, 'increments': increments})
        assert entry['plain_sha256'] == digest(plain) and entry['raw_sha256'] == digest(raw)
        cq, ci = normalize(q), [d * pow(q[1], -1, 83) % 83 for d in increments]
        assert entry['canonical_q'] == cq
        mechanical(raw, cq, ci, plain)
        true_stats = split_stats(raw, cq)
        check_stats(entry['true_key_statistics'], true_stats)
        assert len(true_stats['training']['support']) <= 26
        missing = sorted(set(range(83)) - set(sum(raw.values(), [])))
        prefix_missing = sorted(set(range(83)) - set(sum(prefix(raw).values(), [])))
        assert entry['unobserved_raw_labels'] == missing and entry['unobserved_prefix_labels'] == prefix_missing
        assert len(entry['invariances']) == 16
        old_codes = wheel_decode(raw, cq)
        for j, invariant in enumerate(entry['invariances']):
            perm = [0] + random.Random(SEED + 40000 + 100 * i + j).sample(range(1, 83), 82)
            changed = {name: [perm[c] for c in raw[name]] for name in NAMES}
            assert all([perm.index(c) for c in changed[name]] == raw[name] for name in NAMES)
            rq = [cq[perm.index(c)] for c in range(83)]
            scale = pow(rq[1], -1, 83)
            rq = [c * scale % 83 for c in rq]
            ri = [d * scale % 83 for d in ci]
            mechanical(changed, rq, ri, plain)
            new_codes = wheel_decode(changed, rq)
            assert new_codes == {name: [d * scale % 83 for d in row] for name, row in old_codes.items()}
            new_stats = split_stats(changed, rq)
            assert math.isclose(new_stats['training']['score'], true_stats['training']['score'], abs_tol=1e-8)
            assert math.isclose(new_stats['suffix']['score'], true_stats['suffix']['score'], abs_tol=1e-8)
            assert invariant == {'index': j, 'permutation_sha256': digest(perm), 'raw_sha256': digest(changed),
                                 'q_sha256': digest(rq), 'increment_sha256': digest(ri), 'scale': scale,
                                 'codes_sha256': digest(new_codes), 'entropy_invariant': True}
        if missing:
            assert entry['status'] == 'UNKNOWN_COVERAGE' and entry['fit'] is None and entry['passed'] is False
            checked = {'status': 'UNKNOWN_COVERAGE_RETAINED', 'passed': False, 'proposals': 0}
        else:
            checked = audit_fit(entry['fit'], prefix(raw), 83, SEED + 500 + i)
            audit['total_proposals'] += checked['proposals']
            assert entry['status'] == entry['fit']['status']
            passed = False
            if entry['fit']['status'] == 'HEURISTIC_CANDIDATE':
                fitted_stats = split_stats(raw, entry['fit']['q'])
                check_stats(entry['fitted_key_statistics'], fitted_stats)
                assert entry['q_positions_matching'] == sum(a == b for a, b in zip(cq, entry['fit']['q']))
                exact = cq == entry['fit']['q']
                assert entry['exact_normalized_q'] == exact
                passed = exact and len(fitted_stats['training']['support']) <= 26 and fitted_stats['suffix_membership'] >= .9
                gaps = {part: true_stats[part]['score'] - fitted_stats[part]['score'] for part in ('training', 'suffix')}
                for part in gaps:
                    assert math.isclose(entry['oracle_true_minus_selected'][part], gaps[part], abs_tol=1e-8)
                checked.update(q_positions_matching=entry['q_positions_matching'], suffix_membership=fitted_stats['suffix_membership'])
            assert entry['passed'] == passed
            checked['passed'] = passed
        audit['full_plants'].append(checked)
    assert report['capability_gate_passed'] == all(entry['passed'] for entry in report['full_plants'])
    assert audit['total_proposals'] <= 16000000
    audit['capability_gate_passed'] = report['capability_gate_passed']
    audit['mechanical_invariances_checked'] = 128
    output = ROOT / 'results/increment_entropy_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent wheel/source/key/histogram/gauge/budget/selection/oracle/gate audit')
    print('Full plants:', audit['full_plants'])
    print('Total proposals:', audit['total_proposals'], '; capability gate:', audit['capability_gate_passed'])
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
