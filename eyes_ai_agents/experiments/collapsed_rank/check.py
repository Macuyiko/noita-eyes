"""N56 independent literal deck/plaintext sums and log-domain validation.

Never imports producer or fits an unknown key/channel.
"""
import hashlib
import itertools
import json
import math
import random
import sys
import unicodedata
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def ranks_by_positions(row, initial):
    position = {c: r for r, c in enumerate(initial)}
    output = []
    for c in row:
        rank = position[c]
        output.append(rank)
        for other in position:
            if position[other] < rank:
                position[other] += 1
        position[c] = 0
    return output


def hidden_plaintext_sum(ranks, pi, A, C):
    total = F(0)
    for text in itertools.product(range(len(pi)), repeat=len(ranks)):
        probability = pi[text[0]] if text else F(1)
        for t, letter in enumerate(text):
            probability *= C[ranks[t]][letter]
            if t:
                probability *= A[text[t - 1]][letter]
        total += probability
    return total


def literal(rows, pi, A, C):
    n = len(C)
    marginal = [F(0)] * len(rows)
    joint = F(0)
    for initial in itertools.permutations(range(n)):
        values = [hidden_plaintext_sum(ranks_by_positions(row, initial), pi, A, C) for row in rows]
        joint += math.prod(values)
        marginal = [a + b for a, b in zip(marginal, values)]
    marginal = [v / math.factorial(n) for v in marginal]
    return {'marginals': [str(v) for v in marginal], 'shared_joint': str(joint / math.factorial(n)),
            'independent_product': str(math.prod(marginal)), 'initial_decks': math.factorial(n)}


def normalized(path):
    lines = Path(path).read_bytes().decode('utf-8-sig').splitlines()
    start = [i for i, line in enumerate(lines) if line.startswith('*** START OF ') and line.rstrip().endswith('***')]
    end = [i for i, line in enumerate(lines) if line.startswith('*** END OF ') and line.rstrip().endswith('***')]
    assert len(start) == len(end) == 1
    letters = ''.join(c for c in unicodedata.normalize('NFC', '\n'.join(lines[start[0] + 1:end[0]])).lower() if 'a' <= c <= 'z')
    return [ord(c) - 97 for c in letters], hashlib.sha256(letters.encode()).hexdigest()


def model():
    values, text_hash = normalized(ROOT / 'experiments/homophonic_language/resources/en.txt')
    assert text_hash == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    train = values[:7 * len(values) // 10]
    counts, pairs, totals = Counter(train), Counter(zip(train, train[1:])), Counter(train[:-1])
    pi = np.array([(counts[l] + 0.5) / (len(train) + 13) for l in range(26)])
    A = np.array([[(pairs[a, b] + 20 * pi[b]) / (totals[a] + 20) for b in range(26)] for a in range(26)])
    return pi, A


def summaries(raw):
    panels = {}
    for name, row in raw.items():
        recent, facts = [], []
        for c in row:
            s = len(recent)
            rank = recent.index(c) if c in recent else None
            facts.append({'seen_before': s, 'repeat_rank': rank})
            if rank is not None:
                recent.pop(rank)
            recent.insert(0, c)
        cut = 2 * len(row) // 3
        panels[name] = {'cut': cut, 'distinct_training': len(set(row[:cut])),
                        'training_repeats': sum(x['repeat_rank'] is not None for x in facts[:cut]),
                        'suffix_repeats': sum(x['repeat_rank'] is not None for x in facts[cut:]), 'causal': facts}
    M = max(p['distinct_training'] for p in panels.values())
    return {'panels': panels, 'M': M, 'tail_interval': [M, 83], 'tail_size': 83 - M,
            'suffix_repeats_in_training_unresolved_tail': sum(x['repeat_rank'] is not None and x['repeat_rank'] >= M
                                                            for p in panels.values() for x in p['causal'][p['cut']:])}


def log_forward(row, pi, A, C):
    recent, logalpha, history = [], None, []
    logA = np.log(A)
    for c in row:
        if c in recent:
            rank = recent.index(c)
            emission = C[rank]
            recent.pop(rank)
        else:
            s = len(recent)
            emission = np.array([sum(float(C[r, l]) for r in range(s, len(C))) / (len(C) - s) for l in range(len(pi))])
        recent.insert(0, c)
        loge = np.array([math.log(float(x)) if x > 0 else -np.inf for x in emission])
        logalpha = np.log(pi) + loge if logalpha is None else np.logaddexp.reduce(logalpha[:, None] + logA, axis=0) + loge
        history.append(float(np.logaddexp.reduce(logalpha)))
    return history


def check_scores(raw, pi, A, C, recorded):
    prefix, full, suffix = 0.0, 0.0, 0.0
    for name, row in raw.items():
        hist = log_forward(row, pi, A, C)
        cut = 2 * len(row) // 3
        p, f = hist[cut - 1], hist[-1]
        entry = recorded['panels'][name]
        assert abs(entry['prefix_logprob'] - p) < 1e-8
        assert abs(entry['full_logprob'] - f) < 1e-8
        assert abs(entry['conditional_suffix_logprob'] - (f - p)) < 1e-8
        prefix, full, suffix = prefix + p, full + f, suffix + f - p
    assert abs(recorded['prefix_log_product'] - prefix) < 1e-8
    assert abs(recorded['full_log_product'] - full) < 1e-8
    assert abs(recorded['conditional_suffix_log_product'] - suffix) < 1e-8


def rejected(call):
    try:
        call()
    except AssertionError:
        return True
    raise AssertionError('Invalid probability/model fixture accepted')


def equal(a, b):
    assert a == b


def validate_channel(C):
    assert C and C[0]
    assert all(len(row) == len(C[0]) and all(v >= 0 for v in row) for row in C)
    assert all(v == 0 for v in C[0])
    assert all(sum(row[l] for row in C) == 1 for l in range(len(C[0])))


def main():
    path = ROOT / 'results/collapsed_rank.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    assert report['run_status'] == 'FINISHED_SUPPLIED_CHANNEL_VALIDATION_INDEPENDENT_AUDIT_PENDING'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected
    tiny_decks, tiny_plaintext_terms, disagreements = 0, 0, 0
    assert len(report['tiny']) == 64
    for i, item in enumerate(report['tiny']):
        pi = list(map(F, item['pi']))
        A, C = [[F(v) for v in row] for row in item['A']], [[F(v) for v in row] for row in item['C']]
        validate_channel(C)
        assert sum(pi) == 1 and all(sum(row) == 1 for row in A) and all(v == 0 for v in C[0])
        assert all(sum(row[l] for row in C) == 1 for l in range(2))
        assert len(C) == 3 + i % 3 and item['index'] == i
        # Independently reconstruct the frozen RNG/source fixture, not its probabilities.
        number = int.from_bytes(hashlib.sha256(f'N56|2026102956|tiny|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng = random.Random(number)
        def draw(size):
            weights = [rng.randint(1, 7) for _ in range(size)]
            return [F(v, sum(weights)) for v in weights]
        assert pi == draw(2) and A == [draw(2), draw(2)]
        expected_C = [[F(0), F(0)] for _ in C]
        if i < 32:
            for l in range(2):
                for r, value in enumerate(draw(len(C) - 1), 1):
                    expected_C[r][l] = value
        else:
            mapping = [0, 1] + [rng.randrange(2) for _ in range(len(C) - 3)]
            rng.shuffle(mapping)
            for r, l in enumerate(mapping, 1):
                expected_C[r][l] = F(1, mapping.count(l))
        assert C == expected_C
        assert item['raw'] == [[rng.randrange(len(C)) for _ in range(3)] for _ in range(2)]
        exact = literal(item['raw'], pi, A, C)
        assert exact == item['literal'] and item['collapsed'] == exact['marginals']
        agreement = F(exact['shared_joint']) == F(exact['independent_product'])
        assert agreement == item['shared_equals_independent']
        disagreements += not agreement
        tiny_decks += math.factorial(len(C))
        tiny_plaintext_terms += math.factorial(len(C)) * 2 * 2 ** 3
    normalization_paths = 0
    for index, record in enumerate(report['normalization']):
        tiny = report['tiny'][index]
        pi, A, C = list(map(F, tiny['pi'])), [[F(v) for v in row] for row in tiny['A']], [[F(v) for v in row] for row in tiny['C']]
        n, total, zeros = len(C), F(0), 0
        for row in itertools.product(range(n), repeat=3):
            probability = F(literal([row], pi, A, C)['marginals'][0])
            total += probability
            if row[0] == row[1] or row[1] == row[2]:
                assert probability == 0
                zeros += 1
            normalization_paths += 1
        assert total == 1 and record['total_probability'] == '1' and record['raw_paths'] == n ** 3 and record['adjacent_zero_paths'] == zeros
        first = [literal([[c]], pi, A, C)['marginals'][0] for c in range(n)]
        assert first == record['first_output_probabilities'] == [str(F(1, n))] * n
    half = [F(1, 2), F(1, 2)]
    C3 = [[F(0), F(0)], [F(1), F(0)], [F(0), F(1)]]
    for entry, rows, expected_joint in zip(report['shared_counterexamples'], ([[0], [0]], [[0], [1]]), (F(1, 6), F(1, 12))):
        assert entry['raw'] == rows
        exact = literal(rows, half, [half, half], C3)
        assert {k: entry[k] for k in exact} == exact
        assert F(exact['shared_joint']) == expected_joint and F(exact['independent_product']) == F(1, 9)
    witness = report['tail_witness']
    fixed = witness['fixture']
    pi5, A5, C5 = list(map(F, fixed['pi'])), [[F(v) for v in row] for row in fixed['A']], [[F(v) for v in row] for row in fixed['C']]
    assert fixed['raw'] == [[0, 1, 0], [0, 2, 0]] and witness['M'] == 2 and witness['swap'] == [2, 4]
    assert pi5 == [F(2, 5), F(3, 5)] and A5 == [[F(3, 4), F(1, 4)], [F(1, 3), F(2, 3)]]
    assert C5 == [[F(0), F(0)]] + [[F(r, 10), F(5 - r, 10)] for r in range(1, 5)]
    alias5 = [row[:] for row in C5]
    alias5[2], alias5[4] = alias5[4], alias5[2]
    before, after = literal(fixed['raw'], pi5, A5, C5), literal(fixed['raw'], pi5, A5, alias5)
    assert before == witness['before'] and after == witness['after']
    assert before['marginals'] == after['marginals'] and before['independent_product'] == after['independent_product']
    assert witness['shared_joint_distinguishes'] == (before['shared_joint'] != after['shared_joint'])
    # Exact negative fixtures, never altered original output files.
    negatives = []
    invalid_channel = [row[:] for row in C3]
    invalid_channel[0][0] = F(1)
    for name, call in (
        ('bad_tail_bound', lambda: equal(max(len(set(row)) for row in fixed['raw']) <= 1, True)),
        ('omitted_new_label_denominator', lambda: equal(F(1), F(literal([[0]], half, [half, half], C3)['marginals'][0]))),
        ('cross_panel_join', lambda: equal(F(literal([[0, 0]], half, [half, half], C3)['marginals'][0]), F(1, 6))),
        ('false_shared_product', lambda: equal(F(1, 9), F(1, 6))),
        ('altered_probability', lambda: equal(F(report['tiny'][0]['collapsed'][0]) + 1, F(report['tiny'][0]['literal']['marginals'][0]))),
        ('altered_source_hash', lambda: equal(sha(ROOT / 'data/corpus.json'), '0' * 64)),
        ('invalid_rank0_channel', lambda: validate_channel(invalid_channel)),
    ):
        assert rejected(call)
        negatives.append(name)
    pi, A = model()
    assert hashlib.sha256(pi.astype('<f8').tobytes() + A.astype('<f8').tobytes()).hexdigest() == report['model_sha256']
    source, source_hash = normalized(ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt')
    assert source_hash == report['source_normalized_sha256'] == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    assert len(report['full_validation']) == 16
    keys, distinct_aliases, full_cells = set(), 0, 0
    for i, item in enumerate(report['full_validation']):
        p = item['plant']
        number = int.from_bytes(hashlib.sha256(f'N56|2026102956|positive|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng = random.Random(number)
        initial = rng.sample(range(83), 83)
        counts = [1] * 26
        for _ in range(56):
            l = max(range(26), key=lambda c: pi[c] / (counts[c] + 1))
            counts[l] += 1
        multiset = [l for l in range(26) for _ in range(counts[l])]
        rng.shuffle(multiset)
        mapping = [-1] + multiset
        offset = rng.randrange(len(source) - 1036 + 1)
        assert p['index'] == i and p['initial'] == initial and p['F'] == mapping and p['source_offset'] == offset
        at = 0
        for name, n in zip(NAMES, LENGTHS):
            plain = source[offset + at:offset + at + n]
            assert p['plain'][name] == plain
            expected_inputs = [rng.choice([r for r in range(1, 83) if mapping[r] == l]) for l in plain]
            assert p['ranks'][name] == expected_inputs
            assert ranks_by_positions(p['raw'][name], initial) == expected_inputs
            assert all(mapping[r] == l and r != 0 for r, l in zip(expected_inputs, plain))
            at += n
        assert at == 1036
        assert p['key_sha256'] == digest({'initial': initial, 'F': mapping}) and p['key_sha256'] not in keys
        keys.add(p['key_sha256'])
        for field in ('raw', 'plain', 'ranks'):
            recorded = p['rank_sha256'] if field == 'ranks' else p[field + '_sha256']
            assert digest(p[field]) == recorded
        summary = summaries(p['raw'])
        assert summary == item['causal_summary']
        for name, data in summary['panels'].items():
            for t, fact in enumerate(data['causal']):
                if fact['repeat_rank'] is not None:
                    assert fact['repeat_rank'] == p['ranks'][name][t]
            for fact in data['causal'][:data['cut']]:
                assert fact['repeat_rank'] is None or fact['repeat_rank'] < summary['M']
        C = np.zeros((83, 26))
        for r in range(1, 83):
            C[r, mapping[r]] = 1 / counts[mapping[r]]
        assert hashlib.sha256(C.astype('<f8').tobytes()).hexdigest() == item['channel_sha256']
        check_scores(p['raw'], pi, A, C, item['original'])
        alias = C.copy()
        M = summary['M']
        expected_swap = [M, 82] if M < 82 else None
        assert item['tail_swap'] == expected_swap
        if expected_swap:
            alias[M], alias[82] = C[82], C[M]
        distinct_aliases += not np.array_equal(alias, C)
        assert hashlib.sha256(alias.astype('<f8').tobytes()).hexdigest() == item['alias_channel_sha256']
        check_scores(p['raw'], pi, A, alias, item['alias'])
        assert abs(item['original']['prefix_log_product'] - item['alias']['prefix_log_product']) < 1e-8
        assert abs(item['suffix_logprob_change'] - (item['alias']['conditional_suffix_log_product'] - item['original']['conditional_suffix_log_product'])) < 1e-8
        full_cells += 1036
        print('Verified supplied-channel panel marginals', i, 'M', M, 'distinct alias', not np.array_equal(alias, C), flush=True)
    first = report['full_validation'][0]['plant']
    assert len(report['invariances']) == 32
    for i, record in enumerate(report['invariances']):
        number = int.from_bytes(hashlib.sha256(f'N56|2026102956|rename|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff
        permutation = random.Random(number).sample(range(83), 83)
        assert record['index'] == i and record['permutation'] == permutation
        raw = {name: [permutation[c] for c in row] for name, row in first['raw'].items()}
        initial = [permutation[c] for c in first['initial']]
        assert digest(raw) == record['raw_sha256'] and digest(initial) == record['transported_initial_sha256']
        assert summaries(raw) == report['full_validation'][0]['causal_summary']
        for name, row in raw.items():
            assert ranks_by_positions(row, initial) == first['ranks'][name]
        assert record['scores'] == report['full_validation'][0]['original']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text(encoding='utf-8'))['full']
    corpus = {name: corpus[name] for name in NAMES}
    assert tuple(map(len, corpus.values())) == LENGTHS
    assert summaries(corpus) == report['target_structural']
    assert report['analysis_symbols_loaded'] == 1036 and report['training_cells'] == 688 and report['suffix_cells'] == 348
    assert report['unknown_key_fits'] == report['target_channel_fits'] == report['target_likelihood_calls'] == 0
    output = ROOT / 'results/collapsed_rank_audit.json'
    assert not output.exists()
    audit = {'schema': 'eyes-collapsed-rank-audit-v1', 'result_sha256': sha(path), 'checker_sha256': sha(__file__),
             'tiny_cases': 64, 'tiny_initial_decks': tiny_decks, 'tiny_hidden_plaintext_terms': tiny_plaintext_terms,
             'shared_product_disagreements': disagreements, 'normalization_raw_paths': normalization_paths,
             'fixed_shared_witnesses': 2, 'fixed_tail_joint_distinguishes': witness['shared_joint_distinguishes'],
             'negative_fixtures': negatives, 'supplied_key_full_cells': full_cells,
             'distinct_full_tail_alias_channels': distinct_aliases, 'full_alias_tests': 16, 'global_conjugations': 32,
             'target_M': report['target_structural']['M'], 'target_tail_interval': report['target_structural']['tail_interval'],
             'unknown_key_fits': 0, 'target_likelihood_calls': 0,
             'scope': 'Exact ONE-panel uniform-initial-order marginal; product is NOT shared-Q joint. Tail identifiability limitation only for that product.',
             'status': 'PASS_PROBABILITY_VALIDATION_NOT_KEY_RECOVERY_OR_SOLUTION'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N56 independent literal-deck/plaintext/Fraction/log-domain/source/symmetry audit')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
