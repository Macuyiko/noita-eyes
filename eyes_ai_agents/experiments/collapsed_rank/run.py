"""N56 finite likelihood-identity validation; supplied keys only, zero fits."""
import hashlib
import itertools
import json
import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.collapsed_rank import engine as e

HERE = Path(__file__).resolve().parent


def scores(raw, pi, A, C):
    panels = {}
    for name, row in raw.items():
        history = e.forward(row, pi, A, C)
        cut = 2 * len(row) // 3
        panels[name] = {'prefix_logprob': history[cut - 1], 'full_logprob': history[-1],
                        'conditional_suffix_logprob': history[-1] - history[cut - 1]}
    return {'panels': panels, 'prefix_log_product': sum(v['prefix_logprob'] for v in panels.values()),
            'full_log_product': sum(v['full_logprob'] for v in panels.values()),
            'conditional_suffix_log_product': sum(v['conditional_suffix_logprob'] for v in panels.values()),
            'scope': 'Product of exact single-panel initial-deck marginals, NOT exact shared-Q joint.'}


def main():
    output = ROOT / 'results/collapsed_rank.json'
    assert not output.exists(), 'Preserve original probability validation'
    source_path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert e.sha(source_path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    values, source_hash = e.normalize(source_path)
    assert len(values) == 332392 and source_hash == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    corpus_path = ROOT / 'data/corpus.json'
    assert e.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data = json.loads(corpus_path.read_text(encoding='utf-8'))['full']
    corpus = {name: data[name] for name in e.NAMES}
    assert tuple(map(len, corpus.values())) == e.LENGTHS and sum(map(len, corpus.values())) == 1036
    pi, A = e.language()
    report = {'schema': 'eyes-collapsed-rank-v1', 'coordinates': 'zero-based,header-inclusive,half-open',
              'hashes': {p.relative_to(ROOT).as_posix(): e.sha(p) for p in (
                  HERE / 'PROTOCOL.md', HERE / 'engine.py', Path(__file__), corpus_path, source_path,
                  ROOT / 'experiments/homophonic_language/resources/en.txt')},
              'model_sha256': hashlib.sha256(pi.astype('<f8').tobytes() + A.astype('<f8').tobytes()).hexdigest(),
              'source_normalized_sha256': source_hash, 'tiny': [], 'normalization': [],
              'shared_counterexamples': [], 'tail_witness': None, 'full_validation': [], 'invariances': [],
              'target_structural': None, 'unknown_key_fits': 0, 'target_channel_fits': 0, 'target_likelihood_calls': 0,
              'run_status': 'RUNNING_VALIDATION'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    for i in range(64):
        rows, small_pi, small_A, C = e.tiny(i)
        collapsed = [e.collapsed_fraction(row, small_pi, small_A, C) for row in rows]
        literal = e.joint_fraction(rows, small_pi, small_A, C)
        assert [str(v) for v in collapsed] == literal['marginals']
        item = e.serialize_tiny(rows, small_pi, small_A, C)
        item.update(index=i, collapsed=list(map(str, collapsed)), literal=literal,
                    shared_equals_independent=F(literal['shared_joint']) == F(literal['independent_product']))
        report['tiny'].append(item)
    save()
    for i in (0, 1):
        _, small_pi, small_A, C = e.tiny(i)
        n = len(C)
        total, adjacent_zero, count = F(0), 0, 0
        for row in itertools.product(range(n), repeat=3):
            probability = e.collapsed_fraction(list(row), small_pi, small_A, C)
            total += probability
            count += 1
            if row[0] == row[1] or row[1] == row[2]:
                assert probability == 0
                adjacent_zero += 1
        assert total == 1
        first = [e.collapsed_fraction([c], small_pi, small_A, C) for c in range(n)]
        assert first == [F(1, n)] * n
        report['normalization'].append({'n': n, 'raw_paths': count, 'total_probability': str(total),
                                         'adjacent_zero_paths': adjacent_zero, 'first_output_probabilities': list(map(str, first))})
    half = [F(1, 2), F(1, 2)]
    C3 = [[F(0), F(0)], [F(1), F(0)], [F(0), F(1)]]
    for rows, joint in (([[0], [0]], F(1, 6)), ([[0], [1]], F(1, 12))):
        values3 = e.joint_fraction(rows, half, [half, half], C3)
        assert F(values3['shared_joint']) == joint and F(values3['independent_product']) == F(1, 9)
        report['shared_counterexamples'].append({'raw': rows, **values3})
    C5 = [[F(0), F(0)]] + [[F(r, 10), F(5 - r, 10)] for r in range(1, 5)]
    pi5, A5 = [F(2, 5), F(3, 5)], [[F(3, 4), F(1, 4)], [F(1, 3), F(2, 3)]]
    rows5 = [[0, 1, 0], [0, 2, 0]]
    swapped = [row[:] for row in C5]
    swapped[2], swapped[4] = swapped[4], swapped[2]
    before = e.joint_fraction(rows5, pi5, A5, C5)
    after = e.joint_fraction(rows5, pi5, A5, swapped)
    assert before['marginals'] == after['marginals'] and before['independent_product'] == after['independent_product']
    report['tail_witness'] = {'fixture': e.serialize_tiny(rows5, pi5, A5, C5), 'M': 2, 'swap': [2, 4],
                              'before': before, 'after': after, 'shared_joint_distinguishes': before['shared_joint'] != after['shared_joint']}
    save()
    first_plant = None
    keys = set()
    for i in range(16):
        p = e.positive(i, values, pi)
        assert p['key_sha256'] not in keys
        keys.add(p['key_sha256'])
        C = e.channel(p['F'])
        summary = e.summarize(p['raw'])
        for name, row in p['raw'].items():
            assert e.physical_ranks(row, p['initial']) == p['ranks'][name]
            for t, item in enumerate(summary['panels'][name]['causal']):
                r = p['ranks'][name][t]
                assert r != 0 and p['F'][r] == p['plain'][name][t]
                if item['repeat_rank'] is not None:
                    assert item['repeat_rank'] == r
        original = scores(p['raw'], pi, A, C)
        M = summary['M']
        alias_C = C.copy()
        swap = [M, 82] if M < 82 else None
        if swap:
            alias_C[[M, 82]] = alias_C[[82, M]]
        alias = scores(p['raw'], pi, A, alias_C)
        assert abs(original['prefix_log_product'] - alias['prefix_log_product']) < 1e-9
        report['full_validation'].append({'plant': p, 'causal_summary': summary,
                                          'channel_sha256': hashlib.sha256(C.astype('<f8').tobytes()).hexdigest(),
                                          'original': original, 'tail_swap': swap, 'alias': alias,
                                          'alias_channel_sha256': hashlib.sha256(alias_C.astype('<f8').tobytes()).hexdigest(),
                                          'suffix_logprob_change': alias['conditional_suffix_log_product'] - original['conditional_suffix_log_product']})
        first_plant = p if first_plant is None else first_plant
        save()
        print('Supplied-key validation', i, 'M', M, 'tail', 83 - M,
              'suffix logprob change', report['full_validation'][-1]['suffix_logprob_change'], flush=True)
    for i in range(32):
        rng = random.Random(e.seed('rename', i))
        permutation = rng.sample(range(83), 83)
        raw = {name: [permutation[c] for c in row] for name, row in first_plant['raw'].items()}
        initial = [permutation[c] for c in first_plant['initial']]
        for name, row in raw.items():
            assert e.physical_ranks(row, initial) == first_plant['ranks'][name]
        result = scores(raw, pi, A, e.channel(first_plant['F']))
        assert result == report['full_validation'][0]['original']
        report['invariances'].append({'index': i, 'permutation': permutation, 'raw_sha256': e.digest(raw),
                                       'transported_initial_sha256': e.digest(initial), 'scores': result})
    report['target_structural'] = e.summarize(corpus)
    report['analysis_symbols_loaded'] = 1036
    report['training_cells'] = 688
    report['suffix_cells'] = 348
    report['run_status'] = 'FINISHED_SUPPLIED_CHANNEL_VALIDATION_INDEPENDENT_AUDIT_PENDING'
    save()
    print('Tiny shared vs independent disagreements:', sum(not t['shared_equals_independent'] for t in report['tiny']))
    print('Frozen tail shared-joint witness:', report['tail_witness']['shared_joint_distinguishes'])
    print('Target structural M/tail:', report['target_structural']['M'], report['target_structural']['tail_interval'])
    print('Result SHA256:', e.sha(output))


if __name__ == '__main__':
    main()
