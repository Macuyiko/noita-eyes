"""Retrospective conditional gap-count sensitivity; no cipher/key fitting."""
import hashlib
import itertools
import json
import math
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
SEED, DRAWS, MAX_LAG, ATTEMPTS = 2026102714, 2048, 40, 10000


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class SamplingLimit(RuntimeError):
    pass


def literal_runs(corpus):
    result = []
    for a, b in itertools.combinations(NAMES, 2):
        left, right = corpus[a], corpus[b]
        for i in range(len(left)):
            for j in range(len(right)):
                if left[i] != right[j] or (i and j and left[i - 1] == right[j - 1]):
                    continue
                size = 0
                while i + size < len(left) and j + size < len(right) and left[i + size] == right[j + size]:
                    size += 1
                if size >= 4:
                    result.append([a, i, b, j, size])
    return sorted(result)


def mask_for(corpus):
    mask = {name: [False] * len(corpus[name]) for name in NAMES}
    contexts = json.loads((HERE / 'contexts.json').read_text())
    regions = contexts['regions'].copy()
    assert contexts['plaintext_equalities_asserted'] is False
    anchors = [('E1',40,[47,44,48,42]), ('E1',68,[71,11,74,56]),
               ('W1',34,[26,54,20,14,21,70,47,44,48,42,19,48,13,47,19,49,44,26,59,77,64,43,79,28,72,64]),
               ('W1',64,[67,6,33,25,64,81,68,46,17,36,13,17,21,68,13,9,46,67,57,34,62,82,15,10,73,62]),
               ('E2',39,[16,56,19,47]), ('E2',74,[42,37,30,22]),
               ('W2',18,[55,61,47,12]), ('E3',24,[59,41,80,13]), ('W3',23,[32,11,18,19]),
               ('E4',37,[75,48,54,55]), ('W4',39,[81,39,14,78]), ('E5',38,[48,54,55,52]),
               ('E4',68,[79,57,4,56]), ('W4',71,[63,5,37,19]), ('E5',69,[9,6,60,5])]
    assert [(name, start) for name, start, _ in anchors] == [(name, start) for name, start, _ in regions]
    for name, start, values in anchors:
        assert corpus[name][start:start + len(values)] == values, ('source-coordinate mismatch', name, start)
    relations = json.loads((ROOT / 'data/relations.json').read_text())
    for a, i, b, j, size in relations['windows']:
        regions.extend(([a, i, i + size], [b, j, j + size]))
    runs = literal_runs(corpus)
    for a, i, b, j, size in runs:
        regions.extend(([a, i, i + size], [b, j, j + size]))
    for name, start, end in regions:
        assert 0 <= start < end <= len(corpus[name])
        mask[name][start:end] = [True] * (end - start)
    return mask, runs


def count_gaps(corpus, mask):
    total, fixed, free = [0] * MAX_LAG, [0] * MAX_LAG, [0] * MAX_LAG
    strata = {'first_three': [0] * MAX_LAG, 'remaining_six': [0] * MAX_LAG}
    for name in NAMES:
        row, pinned = corpus[name], mask[name]
        for lag in range(1, MAX_LAG + 1):
            for i in range(len(row) - lag):
                if row[i] == row[i + lag]:
                    total[lag - 1] += 1
                    if pinned[i] and pinned[i + lag]:
                        fixed[lag - 1] += 1
                    else:
                        free[lag - 1] += 1
                        strata['first_three' if name in NAMES[:3] else 'remaining_six'][lag - 1] += 1
    return {'total': total, 'both_fixed': fixed, 'free_endpoint': free, 'free_strata': strata}


def sample(corpus, mask, rng):
    result, attempts = {}, {}
    for name in NAMES:
        original = corpus[name]
        free = [i for i, fixed in enumerate(mask[name]) if not fixed]
        values = [original[i] for i in free]
        for attempt in range(1, ATTEMPTS + 1):
            proposal = values.copy()
            rng.shuffle(proposal)
            row = original.copy()
            for i, value in zip(free, proposal):
                row[i] = value
            if all(a != b for a, b in zip(row, row[1:])):
                result[name], attempts[name] = row, attempt
                break
        else:
            raise SamplingLimit(f'{name}: {ATTEMPTS} no-double conditioning proposals exhausted')
    return result, attempts


def verify_structure(proposal, corpus, mask):
    changed = free = 0
    for name in NAMES:
        assert len(proposal[name]) == len(corpus[name])
        assert Counter(proposal[name]) == Counter(corpus[name])
        assert all(a != b for a, b in zip(proposal[name], proposal[name][1:]))
        for i, fixed in enumerate(mask[name]):
            if fixed:
                assert proposal[name][i] == corpus[name][i]
            else:
                free += 1
                changed += proposal[name][i] != corpus[name][i]
    return changed / free


def tiny_oracle():
    cases = [([0,1,2,0,1,2], [0,5]), ([0,1,0,2,1,2], [1,4]),
             ([2,0,1,0,2,1], [0,1]), ([0,2,1,0,2,1], [2,3])]
    result = []
    for case, (row, fixed) in enumerate(cases):
        mask = [i in fixed for i in range(len(row))]
        free = [i for i in range(len(row)) if not mask[i]]
        valid = set()
        for permutation in set(itertools.permutations(row[i] for i in free)):
            candidate = row.copy()
            for i, value in zip(free, permutation):
                candidate[i] = value
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                valid.add(tuple(candidate))
                # Independent equal-position-pair oracle for this tiny row.
                direct = [sum(candidate[i] == candidate[i + lag] for i in range(len(candidate) - lag))
                          for lag in range(1, MAX_LAG + 1)]
                paired = [0] * MAX_LAG
                for i, j in itertools.combinations(range(len(candidate)), 2):
                    if candidate[i] == candidate[j]:
                        paired[j - i - 1] += 1
                assert direct == paired
        rng, observed = random.Random(SEED + 20000 + case), set()
        for _ in range(1000):
            for attempt in range(ATTEMPTS):
                values = [row[i] for i in free]
                rng.shuffle(values)
                candidate = row.copy()
                for i, value in zip(free, values):
                    candidate[i] = value
                if all(a != b for a, b in zip(candidate, candidate[1:])):
                    observed.add(tuple(candidate))
                    break
            else:
                raise SamplingLimit('tiny conditional sampler exhausted')
        assert observed == valid
        result.append({'case': case, 'valid_permutations': len(valid), 'sampled_support_exact': True})
    return result


def plant_positive(corpus, mask, seed):
    rng = random.Random(seed)
    payload, _ = sample(corpus, mask, rng)
    baseline = count_gaps(payload, mask)['free_endpoint'][3]
    current, accepted = baseline, 0
    pairs = [(name, i, j) for name in NAMES for i, j in itertools.combinations(
        [index for index, pinned in enumerate(mask[name]) if not pinned], 2)]
    used_proposals = 0
    for proposal in range(1, 200001):
        if current == baseline + 12:
            break
        used_proposals = proposal
        name, i, j = rng.choice(pairs)
        row = payload[name]
        starts = {at for p in (i, j) for at in (p, p - 4) if 0 <= at < len(row) - 4}
        before = sum(row[at] == row[at + 4] for at in starts)
        row[i], row[j] = row[j], row[i]
        adjacent = {at for p in (i, j) for at in (p, p - 1) if 0 <= at < len(row) - 1}
        no_doubles = all(row[at] != row[at + 1] for at in adjacent)
        change = sum(row[at] == row[at + 4] for at in starts) - before
        if no_doubles and change > 0 and current + change <= baseline + 12:
            current += change
            accepted += 1
        else:
            row[i], row[j] = row[j], row[i]
    if current != baseline + 12:
        return {'status': 'UNKNOWN_POSITIVE_GENERATION', 'seed': seed, 'baseline': baseline,
                'achieved': current, 'proposals': 200000}
    assert current == baseline + 12
    verify_structure(payload, corpus, mask)
    assert count_gaps(payload, mask)['free_endpoint'][3] == current
    return {'status': 'PLANTED', 'seed': seed, 'baseline': baseline, 'count': current,
            'proposals': used_proposals, 'accepted_swaps': accepted, 'corpus': payload, 'sha256': digest(payload)}


def main():
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert set(corpus) == set(NAMES) and sum(map(len, corpus.values())) == 1036
    assert all(0 <= value <= 82 for row in corpus.values() for value in row)
    assert all(a != b for row in corpus.values() for a, b in zip(row, row[1:]))
    mask, runs = mask_for(corpus)
    receipt = json.loads((HERE / 'resources/receipt.json').read_text())
    if receipt['status'] == 'CACHED':
        assert sha(HERE / 'resources/analytical_overview.txt') == receipt['sha256']
    report = {'schema': 'eyes-conditional-gap-v1', 'seed': SEED, 'conditional_draws': DRAWS,
        'max_lag': MAX_LAG, 'coordinates': 'zero-based, header-inclusive, half-open',
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): sha(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'data/relations.json', HERE / 'contexts.json',
            Path(__file__), HERE / 'PROTOCOL.md', HERE / 'prepare.py', HERE / 'resources/receipt.json')},
        'source_receipt': receipt, 'mask_fixed_indices': {name: [i for i, fixed in enumerate(mask[name]) if fixed] for name in NAMES},
        'mask_sha256': digest(mask), 'literal_copy_runs': runs, 'controls': [], 'positive_controls': [],
        'limitations': ['Already exposed/selected feature and target; retrospective conditional sensitivity, not a discovery p-value.',
            'Known motif/literal regions fixed; arbitrary additional unconstrained long patterns not preserved.',
            'Overlapping windows and strata are not independent replications.',
            'No plaintext equalities, cipher/key fitting, solution or family exclusion claimed.']}
    output = ROOT / 'results/conditional_gap.json'
    try:
        report['tiny_oracle'] = tiny_oracle()
        rng = random.Random(SEED)
        for index in range(DRAWS):
            control, attempts = sample(corpus, mask, rng)
            changed = verify_structure(control, corpus, mask)
            counts = count_gaps(control, mask)
            report['controls'].append({'index': index, 'sha256': digest(control), 'sampling_attempts': attempts,
                                       'free_cell_changed_fraction': changed, 'counts': counts})
        reference = [item['counts']['free_endpoint'][3] for item in report['controls']]
        for index in range(4):
            positive = plant_positive(corpus, mask, SEED + 10000 + index)
            if positive['status'] == 'PLANTED':
                positive['fraction_null_strictly_below'] = sum(value < positive['count'] for value in reference) / DRAWS
                positive['detected'] = positive['fraction_null_strictly_below'] >= .99
            else:
                positive['detected'] = False
            report['positive_controls'].append(positive)
        capable = all(item['detected'] for item in report['positive_controls'])
        report['capability_passed'] = capable
        # Target rank is interpreted only after the positive calibration gate.
        target = count_gaps(corpus, mask)
        report['target_counts'] = target
        summaries = []
        for lag in range(MAX_LAG):
            values = [item['counts']['free_endpoint'][lag] for item in report['controls']]
            actual = target['free_endpoint'][lag]
            mean = sum(values) / DRAWS
            summaries.append({'lag': lag + 1, 'target_total': target['total'][lag],
                'target_both_fixed': target['both_fixed'][lag], 'target_free_endpoint': actual,
                'null_free_mean': mean, 'null_free_sd': math.sqrt(sum((x - mean) ** 2 for x in values) / DRAWS),
                'null_free_min': min(values), 'null_free_max': max(values),
                'null_strictly_below': sum(x < actual for x in values), 'null_equal': values.count(actual),
                'null_strictly_above': sum(x > actual for x in values)})
        report['all_lag_summaries'] = summaries
        report['primary_lag4_residual_lead'] = capable and summaries[3]['null_strictly_below'] / DRAWS >= .99
        report['status'] = ('RESIDUAL_LAG4_LEAD' if report['primary_lag4_residual_lead'] else
                            'NO_RESIDUAL_LAG4_LEAD' if capable else 'UNKNOWN_CAPABILITY_GATE_FAILED')
    except SamplingLimit as error:
        report.update(status='UNKNOWN_CONTROL_SAMPLING', reason=str(error))
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Status:', report['status'])
    if 'all_lag_summaries' in report:
        print('Lag4:', report['all_lag_summaries'][3])
        print('Positive detections:', [item['detected'] for item in report['positive_controls']])
        print('Fixed cells:', sum(map(len, report['mask_fixed_indices'].values())))
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
