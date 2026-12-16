"""Separately preregistered exact solver with early all-different pruning."""
import itertools
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus
from experiments.exact_affine.run import (
    WINDOWS, SEED, BATCH, SECONDS_LIMIT, forest, expressions, cycle_rows,
    eliminate, parameter_forms, fits, extract, digest, file_hash,
    affine_key, generate, sparse_plant, permute, oracle,
)

NODE_LIMIT = 1_000_000


def injective_assignment(label_forms, prime, nodes_left, deadline):
    """Exact DFS; every pruned branch has an already determined collision."""
    variables = label_forms.shape[1] - 1
    supports = [frozenset(np.flatnonzero(row[:-1]).tolist()) for row in label_forms]
    order, assigned, groups = [], set(), []
    while len(order) < variables:
        choices = []
        for variable in range(variables):
            if variable in assigned:
                continue
            newly = [i for i, support in enumerate(supports)
                     if not support <= assigned and support <= assigned | {variable}]
            influence = sum(variable in support for support in supports)
            choices.append((len(newly), influence, -variable, newly))
        _, _, negative_variable, newly = max(choices)
        variable = -negative_variable
        order.append(variable)
        assigned.add(variable)
        groups.append(newly)
    occupied = np.zeros(prime, dtype=bool)
    constant = [i for i, support in enumerate(supports) if not support]
    constant_values = label_forms[constant, -1]
    if len(set(constant_values.tolist())) != len(constant_values):
        return 'EXHAUSTED', None, 0
    occupied[constant_values] = True
    parameters = np.zeros(variables, dtype=np.int64)
    nodes = 0

    def visit(depth):
        nonlocal nodes
        if depth == variables:
            return 'FOUND', parameters.copy()
        if time.monotonic() >= deadline:
            return 'UNKNOWN', None
        variable = order[depth]
        selected = label_forms[groups[depth]]
        base = (selected[:, :-1] @ parameters + selected[:, -1]) % prime
        values = (np.arange(prime)[:, None] * selected[None, :, variable] + base[None, :]) % prime
        bad = np.any(occupied[values], axis=1)
        if values.shape[1] > 1:
            bad |= np.any(np.diff(np.sort(values, axis=1), axis=1) == 0, axis=1)
        for value in range(prime):
            if nodes >= nodes_left or (nodes % 256 == 0 and time.monotonic() >= deadline):
                return 'UNKNOWN', None
            nodes += 1
            if bad[value]:
                continue
            parameters[variable] = value
            occupied[values[value]] = True
            status, result = visit(depth + 1)
            occupied[values[value]] = False
            parameters[variable] = 0
            if status != 'EXHAUSTED':
                return status, result
        return 'EXHAUSTED', None

    status, parameters = visit(0)
    return status, parameters, nodes


def solve(relations, prime=83):
    started = time.monotonic()
    deadline = started + SECONDS_LIMIT
    plan = forest(relations)
    if plan is None:
        key = {'q': list(range(prime)), 'slopes': [1] * 3, 'intercepts': [0] * 3}
        assert fits(key, relations, prime)
        return {'status': 'COMPATIBLE', 'key': key, 'key_sha256': digest(key), 'all_edges_are_loops': True}
    total = (prime - 1) ** 3
    counts = Counter()
    nodes = 0
    examined = 0
    common = {'prime': prime, 'total_slope_triples': total, 'active_labels': len(plan['active']),
              'components': len(plan['roots']), 'cycle_equations': len(plan['cycles']),
              'gauge': {'relation': plan['normalizer'][0], 'q_zero_label': plan['normalizer'][1],
                        'q_one_label': plan['normalizer'][2]}}

    def finish(status, **extra):
        return dict(common, status=status, slope_triples_batched=examined,
                    rejection_counts=dict(counts), partial_branch_tests=nodes,
                    seconds=round(time.monotonic() - started, 6), **extra)

    for start in range(0, total, BATCH):
        if time.monotonic() >= deadline:
            return finish('UNKNOWN', stop_reason='wall-clock budget')
        stop = min(start + BATCH, total)
        ids = np.arange(start, stop, dtype=np.int64)
        base = prime - 1
        slopes = np.stack((ids // (base * base) + 1, ids // base % base + 1, ids % base + 1), axis=1)
        values, intercepts = expressions(slopes, plan, prime)
        width = values.shape[-1]
        early = cycle_rows(values, slopes, intercepts, plan['cycles'][:width + 1], prime)
        _, _, bad = eliminate(early, prime)
        counts['linear_inconsistent_early'] += int(np.sum(bad))
        surviving = np.flatnonzero(~bad)
        examined = stop
        if not len(surviving):
            continue
        remaining_values = values[surviving]
        remaining_slopes = slopes[surviving]
        full = cycle_rows(remaining_values, remaining_slopes, intercepts, plan['cycles'], prime)
        reduced, rank, bad_full = eliminate(full, prime)
        counts['linear_inconsistent_full'] += int(np.sum(bad_full))
        for case in np.flatnonzero(~bad_full):
            forms, free = parameter_forms(reduced[case], rank[case], width, prime)
            observed = remaining_values[case, plan['active']]
            label_forms = observed[:, :-1] @ forms % prime
            label_forms[:, -1] = (label_forms[:, -1] + observed[:, -1]) % prime
            if len({tuple(row) for row in label_forms}) != len(plan['active']):
                counts['forced_collision'] += 1
                continue
            status, parameters, consumed = injective_assignment(label_forms, prime, NODE_LIMIT - nodes, deadline)
            nodes += consumed
            if status == 'UNKNOWN':
                return finish('UNKNOWN', stop_reason='partial-node or wall-clock budget')
            if status == 'EXHAUSTED':
                counts['all_pruned_assignments_noninjective'] += 1
                continue
            labels = (label_forms[:, :-1] @ parameters + label_forms[:, -1]) % prime
            variables = (forms[:, :-1] @ parameters + forms[:, -1]) % prime
            q = [-1] * prime
            for label, value in zip(plan['active'], labels.tolist()):
                q[label] = value
            unused = iter(sorted(set(range(prime)) - set(labels.tolist())))
            for label in range(prime):
                if q[label] == -1:
                    q[label] = next(unused)
            others = [r for r in range(3) if r != plan['normalizer'][0]]
            b = [1 if r == plan['normalizer'][0] else int(variables[others.index(r)]) for r in range(3)]
            key = {'q': q, 'slopes': remaining_slopes[case].tolist(), 'intercepts': b}
            assert fits(key, relations, prime)
            return finish('COMPATIBLE', key=key, key_sha256=digest(key))
    assert sum(counts.values()) == total
    return finish('EXCLUDED', stop_reason='all slope triples exactly rejected; no unresolved branch')


def small_gate(seed):
    rng = random.Random(seed)
    counts = Counter()
    for planted in (False, True):
        for _ in range(32):
            if planted:
                key = affine_key(rng, 5)
                sources = [rng.sample(range(5), rng.randrange(2, 6)) for _ in WINDOWS]
                relations = generate(key, sources, 5)
            else:
                relations = []
                for _ in WINDOWS:
                    mapping = rng.sample(range(5), 5)
                    relations.append([(x, mapping[x]) for x in rng.sample(range(5), rng.randrange(2, 6))])
            possible = oracle(relations)
            result = solve(relations, 5)
            assert result['status'] == ('COMPATIBLE' if possible else 'EXCLUDED')
            counts[f'{"planted" if planted else "arbitrary"}:{result["status"]}'] += 1
    return dict(counts)


def main():
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    output = ROOT / 'results/exact_affine_pruned.json'
    report = {
        'schema': 'eyes-exact-affine-pruned-v2', 'prime': 83, 'windows': WINDOWS,
        'coordinates': 'zero-based, header-inclusive, half-open',
        'total_symbols_loaded': 1036, 'corpus_lengths': lengths, 'seed': SEED,
        'numpy_version': np.__version__, 'budget': {'batch': BATCH, 'partial_nodes_per_fit': NODE_LIMIT,
            'seconds_per_fit': SECONDS_LIMIT, 'slopes_per_fit': 82 ** 3},
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'data/relations.json', ROOT / 'eyes.py', Path(__file__),
            ROOT / 'experiments/exact_affine/run.py', Path(__file__).with_name('PROTOCOL.md'))},
        'limitations': ['All real named window cells are fitting data; no real predictive holdout.',
            'Previously inspected alignments; old calibration examples exposed, fresh seeds frozen in protocol.',
            'A witness proves only the specified common-affine compatibility, not an actual encryption key.',
            'UNKNOWN is not exclusion; EXCLUDED requires independent elimination audit.',
            'N03 capability failure is preserved unchanged; this is a distinct algorithm experiment.',
            'Control rejection frequencies are not significance or evidence of plaintext meaning.'],
        'gate_passed': False, 'run_status': 'calibrating',
        'dense_seeds': [SEED + base + i for base in (100, 1100) for i in range(4)],
        'sparse_seeds': [SEED + base + i for base in (200, 1200) for i in range(8)],
    }

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    report['small_old'] = small_gate(SEED + 1)
    report['small_fresh'] = small_gate(SEED + 1001)
    print('Tiny oracle gates:', report['small_old'], report['small_fresh'], flush=True)
    save()
    report['dense_predictive_recovery'] = []
    for seed in report['dense_seeds']:
        rng = random.Random(seed)
        key = affine_key(rng, 83)
        sources = [rng.sample(range(83), 83) for _ in WINDOWS]
        relations = generate(key, sources, 83)
        result = solve([pairs[:2 * len(pairs) // 3] for pairs in relations])
        predicted = result['status'] == 'COMPATIBLE' and fits(result['key'], relations, 83)
        report['dense_predictive_recovery'].append(dict(result, frozen_suffix_pass=predicted,
                                                       seed=seed, planted_key_sha256=digest(key)))
        save()
        print('Dense', seed, result['status'], 'suffix=', predicted, flush=True)
        if not predicted:
            report.update(run_status='capability gate failed', gate_failure='dense recovery/prediction')
            save()
            return
    report['sparse_overlap_recovery'] = []
    for seed in report['sparse_seeds']:
        synthetic, key = sparse_plant(lengths, seed)
        result = solve(extract(synthetic))
        report['sparse_overlap_recovery'].append(dict(result, seed=seed, synthetic_corpus_sha256=digest(synthetic),
                                                     planted_key_sha256=digest(key)))
        save()
        print('Sparse', seed, result['status'], 'nodes=', result.get('partial_branch_tests'), flush=True)
        if result['status'] != 'COMPATIBLE':
            report.update(run_status='capability gate failed', gate_failure='sparse recovery')
            save()
            return
    report.update(gate_passed=True, run_status='real and controls')
    report['real'] = solve(extract(corpus))
    print('Real:', {k: v for k, v in report['real'].items() if k != 'key'}, flush=True)
    save()
    report['global_relabeling_check'] = solve(extract(permute(corpus, SEED + 300)))
    save()
    report['specificity_controls'] = []
    for seed in range(8):
        control = permute(corpus, SEED + 400 + seed, per_panel=True)
        for name in NAMES:
            assert control[name][1:3] == corpus[name][1:3]
        for name in ('E1', 'W1', 'E2'):
            assert control[name][1:25] == corpus[name][1:25]
        result = solve(extract(control))
        report['specificity_controls'].append(dict(result, corpus_sha256=digest(control)))
        print('Control', seed, result['status'], flush=True)
        save()
    report['run_status'] = 'finished; independent audit still required'
    save()
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
