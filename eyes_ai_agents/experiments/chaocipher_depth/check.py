"""Independent position-array replay, exhaustive tiny oracle and ambiguity audit."""
import hashlib
import itertools
import json
import math
import random
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
SEED = 2026102728


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def position_replay(raw, key, encode=False, right_key=None):
    n = len(key)
    right = list(range(n)) if right_key is None else right_key
    result = {}
    for name, row in raw.items():
        lp, rp = [key.index(c) for c in range(n)], [right.index(c) for c in range(n)]
        output = []
        for value in row:
            r = (rp if encode else lp)[value]
            output.append((lp if encode else rp).index(r))
            new = []
            for positions, shift, cut in ((lp, r, 1), (rp, r + 1, 2)):
                values = []
                for p in positions:
                    x = (p - shift) % n
                    values.append(n // 2 if x == cut else x - 1 if cut < x <= n // 2 else x)
                assert sorted(values) == list(range(n))
                new.append(values)
            lp, rp = new
        result[name] = output
    return result


def prefixes(raw, depth):
    return {name: row[:depth] for name, row in raw.items()}


def verify_bound(stored, n, observed):
    k = n - len(observed)
    assert stored['unseen_count'] == k and stored['distinct_key_lower_bound'] == str(math.factorial(k))
    assert math.isclose(stored['log2_lower_bound'], math.log2(math.factorial(k)), abs_tol=1e-10)


def verify_score(stored, codes):
    flat = [x for row in codes.values() for x in row]
    # Literal ordered-pair counting, independent of the runner's histogram sum.
    hits = sum(a == b for i, a in enumerate(flat) for j, b in enumerate(flat) if i != j)
    pairs = len(flat) * (len(flat) - 1)
    assert stored == {'ordered_coincidences': hits, 'ordered_pairs': pairs, 'empirical_ic': str(Fraction(hits, pairs))}


def verify_analysis(stored, raw, depth, expected_keys=None):
    assert stored['depth'] == depth
    data = prefixes(raw, depth)
    observed = sorted(set(x for row in data.values() for x in row))
    unseen = sorted(set(range(83)) - set(observed))
    assert stored['observed_labels'] == observed and stored['unseen_labels'] == unseen
    verify_bound(stored['bound'], 83, observed)
    a, b = stored['key_a'], stored['key_b']
    if expected_keys is None:
        expected_a = list(range(83))
        expected_b = expected_a.copy()
        expected_b[unseen[0]], expected_b[unseen[1]] = expected_b[unseen[1]], expected_b[unseen[0]]
        assert (a, b) == (expected_a, expected_b)
    else:
        assert (a, b) == expected_keys
    assert sorted(a) == sorted(b) == list(range(83))
    assert all(b != a[i:] + a[:i] for i in range(83))
    assert digest(a) == stored['key_a_sha256'] and digest(b) == stored['key_b_sha256']
    pa, pb = position_replay(data, a), position_replay(data, b)
    assert pa == pb == stored['oracle_prefix_codes'] and sum(map(len, pa.values())) == stored['scored_cells']
    verify_score(stored['prefix_score'], pa)
    fa, fb = position_replay(raw, a), position_replay(raw, b)
    assert digest(fa) == stored['full_codes_a_sha256'] and digest(fb) == stored['full_codes_b_sha256']
    differences = [(name, i) for name in raw for i, (x, y) in enumerate(zip(fa[name], fb[name])) if x != y]
    assert all(i >= depth for name, i in differences)
    assert stored['outside_prefix_differing_cells'] == len(differences)
    assert stored['first_divergence'] == (list(differences[0]) if differences else None)
    return len(unseen)


def audit_gates(gates):
    assert len(gates['tiny']) == 64 and len(gates['full']) == 32
    full_oracle_recoveries = 0
    for i, stored in enumerate(gates['tiny']):
        rng = random.Random(SEED + i)
        key = rng.sample(range(5), 5)
        if i < 48:
            depth = i % 2 + 1
            raw = {name: [rng.randrange(5) for _ in range(8)] for name in ('A', 'B')}
        else:
            depth = 5
            raw = {name: rng.sample(range(5), 5) + [rng.randrange(5) for _ in range(3)] for name in ('A', 'B')}
        assert stored['key'] == key and stored['depth'] == depth and stored['raw'] == raw
        data = prefixes(raw, depth)
        oracle = position_replay(data, key)
        assert oracle == stored['oracle_prefix_codes']
        equivalent = [list(q) for q in itertools.permutations(range(5)) if position_replay(data, q) == oracle]
        assert len(equivalent) == stored['oracle_equivalent_keys'] and key in equivalent
        observed = set(x for row in data.values() for x in row)
        unseen = sorted(set(range(5)) - observed)
        verify_bound(stored['bound'], 5, observed)
        assert len(equivalent) >= math.factorial(len(unseen))
        for images in itertools.permutations(unseen):
            substitution = dict(zip(unseen, images))
            relabeled = [substitution.get(x, x) for x in key]
            assert relabeled in equivalent
        if i >= 48:
            assert equivalent == [key] and len(observed) == 5
            full_oracle_recoveries += 1
    for i, stored in enumerate(gates['full']):
        rng = random.Random(SEED + 100 + i)
        key = rng.sample(range(83), 83)
        plain = {n: [rng.randrange(83) for _ in range(length)] for n, length in zip(NAMES, LENGTHS)}
        raw = position_replay(plain, key, encode=True)
        assert position_replay(raw, key) == plain
        seen = set(x for row in prefixes(raw, 8).values() for x in row)
        unseen = sorted(set(range(83)) - seen)
        tau = list(range(83))
        for a, b in zip(unseen, unseen[1:] + unseen[:1]):
            tau[a] = b
        alternate = [tau[x] for x in key]
        assert stored['raw_sha256'] == digest(raw) and stored['plain_codes_sha256'] == digest(plain)
        assert stored['raw_label_coverage'] == len(set(sum(raw.values(), [])))
        verify_analysis(stored['analysis'], raw, 8, (key, alternate))
        assert stored['analysis']['outside_prefix_differing_cells'] > 0
        first = raw[NAMES[0]][0]
        negative = list(range(83))
        other = (first + 1) % 83
        negative[first], negative[other] = other, first
        negative_key = [negative[x] for x in key]
        assert digest(negative_key) == stored['negative_key_sha256']
        assert position_replay(prefixes(raw, 8), negative_key)[NAMES[0]][0] != plain[NAMES[0]][0]
        right = random.Random(SEED + 10000 + i).sample(range(83), 83)
        decoded = position_replay(raw, key, right_key=right)
        assert decoded == {n: [right[x] for x in row] for n, row in plain.items()}
        assert sorted(Counter(sum(decoded.values(), [])).values()) == sorted(Counter(sum(plain.values(), [])).values())
        assert stored['right_label_gauge_verified']
    population = gates['homophonic_population_example']
    p = list(map(Fraction, population['character_probabilities']))
    assert p == [Fraction(82, 83), Fraction(1, 83)] and population['carrier_counts'] == [82, 1]
    codes = [p[0] / 82] * 82 + [p[1]]
    assert sum(codes) == 1 and len(codes) == 83
    assert population['character_collision'] == str(sum(x * x for x in p)) == '6725/6889'
    assert population['expanded_code_collision'] == str(sum(x * x for x in codes)) == '1/83'
    return {'tiny_complete_oracles': 64, 'complete_observation_oracle_key_recoveries': full_oracle_recoveries,
            'full_size_tied_prefix_divergent_continuation_pairs': 32, 'negative_first_code_controls': 32,
            'right_label_gauge_checks': 32, 'homophonic_population_counterexample': True}


def main():
    path = ROOT / 'results/chaocipher_depth.json'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-chaocipher-short-depth-audit-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['analysis_symbols_loaded'] == 1036 and report['depths'] == [8, 12]
    assert report['optimizer_fits'] == report['plaintext_fits'] == 0
    assert report['run_status'] == 'finished;independent audit pending'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    assert report['hashes']['data/corpus.json'] == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    receipt = json.loads((HERE / 'resources/receipt.json').read_text())
    assert file_hash(HERE / 'resources/lasry.pdf') == receipt['sha256']
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    raw = data['full']
    assert tuple(len(raw[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    audit = {'schema': 'eyes-chaocipher-depth-independent-audit-v1', 'report_sha256': file_hash(path),
             'checker_sha256': file_hash(Path(__file__)), 'gates': audit_gates(report['gates']),
             'target': [], 'control_analyses': 0,
             'scope': 'Identifiability of unmodified prefix objective only;not arbitrary-key cipher exclusion or plaintext.'}
    assert len(report['target']) == 2 and len(report['controls']) == 16
    for depth, target in zip((8, 12), report['target']):
        unseen = verify_analysis(target, raw, depth)
        assert target['outside_prefix_differing_cells'] > 0
        audit['target'].append({'depth': depth, 'unseen_labels': unseen, 'bound': target['bound'],
                                'first_divergence': target['first_divergence']})
    for i, control in enumerate(report['controls']):
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        modified = {n: [permutation[x] for x in row] for n, row in raw.items()}
        assert control['index'] == i and control['permutation_sha256'] == digest(permutation)
        assert control['raw_sha256'] == digest(modified) and len(control['analyses']) == 2
        for stored, target in zip(control['analyses'], report['target']):
            expected = ([permutation[x] for x in target['key_a']], [permutation[x] for x in target['key_b']])
            verify_analysis(stored, modified, target['depth'], expected)
            for field in ('bound', 'oracle_prefix_codes', 'prefix_score', 'first_divergence', 'outside_prefix_differing_cells'):
                assert stored[field] == target[field]
            audit['control_analyses'] += 1
    output = ROOT / 'results/chaocipher_depth_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
