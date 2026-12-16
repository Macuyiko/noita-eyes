"""Exact finite-field slope search, isolated from the evidence baseline."""
import hashlib
import itertools
import json
import random
import sys
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus, partial_bijection, validate

WINDOWS = (('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33),
           ('E4', 68, 'W4', 71, 34))
SEED = 2026102703
BATCH = 4096
ASSIGNMENT_LIMIT = 1_000_000
SECONDS_LIMIT = 180


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def extract(corpus):
    result = []
    for left, start, right, other, length in WINDOWS:
        a, b = corpus[left][start:start + length], corpus[right][other:other + length]
        assert len(a) == len(b) == length and partial_bijection(a, b) is not None
        result.append(list(zip(a, b)))
    return result


def fits(key, relations, prime):
    return (sorted(key['q']) == list(range(prime))
            and all(0 < a < prime for a in key['slopes'])
            and all((key['q'][y] - key['slopes'][r] * key['q'][x]
                     - key['intercepts'][r]) % prime == 0
                    for r, pairs in enumerate(relations) for x, y in pairs))


def forest(relations):
    edges = list(dict.fromkeys((r, a, b) for r, pairs in enumerate(relations) for a, b in pairs))
    normalizer = next((i for i, (_, a, b) in enumerate(edges) if a != b), None)
    if normalizer is None:
        return None
    relation, first, second = edges[normalizer]
    graph = defaultdict(list)
    for i, (r, a, b) in enumerate(edges):
        graph[a].append((b, i, 1))
        graph[b].append((a, i, -1))
    visited = {first, second}
    tree = [(first, second, relation, 1)]
    used = {normalizer}
    roots = [first]
    queue = deque((first, second))
    while True:
        while queue:
            source = queue.popleft()
            for target, index, direction in graph[source]:
                if target in visited:
                    continue
                visited.add(target)
                used.add(index)
                tree.append((source, target, edges[index][0], direction))
                queue.append(target)
        remaining = sorted(set(graph) - visited)
        if not remaining:
            break
        roots.append(remaining[0])
        visited.add(remaining[0])
        queue.append(remaining[0])
    return {'edges': edges, 'tree': tree, 'roots': roots, 'active': sorted(graph),
            'cycles': [edge for i, edge in enumerate(edges) if i not in used],
            'normalizer': [relation, first, second]}


def expressions(slopes, plan, prime):
    size = len(slopes)
    norm_r = plan['normalizer'][0]
    other_intercepts = [r for r in range(3) if r != norm_r]
    variables = 2 + len(plan['roots']) - 1
    width = variables + 1
    intercepts = np.zeros((3, width), dtype=np.int64)
    intercepts[norm_r, -1] = 1
    for i, r in enumerate(other_intercepts):
        intercepts[r, i] = 1
    values = np.zeros((size, prime, width), dtype=np.int64)
    for i, root in enumerate(plan['roots'][1:], 2):
        values[:, root, i] = 1
    inverse = np.array([0] + [pow(i, -1, prime) for i in range(1, prime)], dtype=np.int64)
    for source, target, relation, direction in plan['tree']:
        if direction == 1:
            values[:, target] = (slopes[:, relation, None] * values[:, source]
                                 + intercepts[relation]) % prime
        else:
            values[:, target] = ((values[:, source] - intercepts[relation])
                                 * inverse[slopes[:, relation], None]) % prime
    return values, intercepts


def cycle_rows(values, slopes, intercepts, cycles, prime):
    if not cycles:
        return np.zeros((len(slopes), 0, values.shape[-1]), dtype=np.int64)
    return np.stack([(values[:, b] - slopes[:, r, None] * values[:, a]
                      - intercepts[r]) % prime for r, a, b in cycles], axis=1)


def eliminate(matrix, prime):
    """Batched RREF of exact augmented equations A*x + constant = 0."""
    matrix = matrix.copy()
    size, row_count, width = matrix.shape
    rank = np.zeros(size, dtype=np.int64)
    if row_count == 0:
        return matrix, rank, np.zeros(size, dtype=bool)
    inverse = np.array([0] + [pow(i, -1, prime) for i in range(1, prime)], dtype=np.int64)
    for column in range(width - 1):
        eligible = ((np.arange(row_count)[None, :] >= rank[:, None])
                    & (matrix[:, :, column] != 0))
        selected = np.flatnonzero(np.any(eligible, axis=1))
        if not len(selected):
            continue
        pivot = np.argmax(eligible[selected], axis=1)
        destination = rank[selected]
        old = matrix[selected, destination].copy()
        matrix[selected, destination] = matrix[selected, pivot]
        matrix[selected, pivot] = old
        row = matrix[selected, destination].copy()
        row = row * inverse[row[:, column], None] % prime
        matrix[selected, destination] = row
        factor = matrix[selected, :, column].copy()
        factor[np.arange(len(selected)), destination] = 0
        matrix[selected] = (matrix[selected] - factor[:, :, None] * row[:, None, :]) % prime
        rank[selected] += 1
    bad = np.any(np.all(matrix[:, :, :-1] == 0, axis=2) & (matrix[:, :, -1] != 0), axis=1)
    return matrix, rank, bad


def parameter_forms(reduced, rank, width, prime):
    pivots = [next(i for i, value in enumerate(row[:-1]) if value) for row in reduced[:rank]]
    free = [i for i in range(width - 1) if i not in pivots]
    forms = np.zeros((width - 1, len(free) + 1), dtype=np.int64)
    for index, variable in enumerate(free):
        forms[variable, index] = 1
    for row, variable in zip(reduced[:rank], pivots):
        forms[variable, -1] = -row[-1] % prime
        forms[variable, :-1] = -row[free] % prime
    return forms, free


def solve(relations, prime=83):
    assert len(relations) == 3
    started = time.monotonic()
    plan = forest(relations)
    if plan is None:
        key = {'q': list(range(prime)), 'slopes': [1] * 3, 'intercepts': [0] * 3}
        assert fits(key, relations, prime)
        return {'status': 'COMPATIBLE', 'key': key, 'key_sha256': digest(key), 'all_edges_are_loops': True}
    total = (prime - 1) ** 3
    counts = Counter()
    assignments = 0
    examined = 0
    common = {'prime': prime, 'total_slope_triples': total, 'active_labels': len(plan['active']),
              'components': len(plan['roots']), 'cycle_equations': len(plan['cycles']),
              'gauge': {'relation': plan['normalizer'][0], 'q_zero_label': plan['normalizer'][1],
                        'q_one_label': plan['normalizer'][2]}}

    def finish(status, **extra):
        return dict(common, status=status, slope_triples_batched=examined,
                    rejection_counts=dict(counts), free_assignments_tested=assignments,
                    seconds=round(time.monotonic() - started, 6), **extra)

    for start in range(0, total, BATCH):
        if time.monotonic() - started >= SECONDS_LIMIT:
            return finish('UNKNOWN', stop_reason='wall-clock budget')
        stop = min(start + BATCH, total)
        index = np.arange(start, stop, dtype=np.int64)
        base = prime - 1
        slopes = np.stack((index // (base * base) + 1, index // base % base + 1,
                           index % base + 1), axis=1)
        values, intercepts = expressions(slopes, plan, prime)
        width = values.shape[-1]
        early_cycles = plan['cycles'][:width + 1]
        early = cycle_rows(values, slopes, intercepts, early_cycles, prime)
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
            if time.monotonic() - started >= SECONDS_LIMIT:
                return finish('UNKNOWN', stop_reason='wall-clock budget')
            forms, free = parameter_forms(reduced[case], rank[case], width, prime)
            observed = remaining_values[case, plan['active']]
            label_forms = observed[:, :-1] @ forms % prime
            label_forms[:, -1] = (label_forms[:, -1] + observed[:, -1]) % prime
            if len({tuple(row) for row in label_forms}) != len(plan['active']):
                counts['forced_collision'] += 1
                continue
            for parameters in itertools.product(range(prime), repeat=len(free)):
                if assignments >= ASSIGNMENT_LIMIT:
                    return finish('UNKNOWN', stop_reason='free-assignment budget')
                if assignments % 256 == 0 and time.monotonic() - started >= SECONDS_LIMIT:
                    return finish('UNKNOWN', stop_reason='wall-clock budget')
                assignments += 1
                parameters = np.array(parameters, dtype=np.int64)
                labels = (label_forms[:, :-1] @ parameters + label_forms[:, -1]) % prime
                if len(set(labels.tolist())) != len(labels):
                    continue
                variables = (forms[:, :-1] @ parameters + forms[:, -1]) % prime
                q = [-1] * prime
                for label, value in zip(plan['active'], labels.tolist()):
                    q[label] = value
                unused = iter(sorted(set(range(prime)) - set(labels.tolist())))
                for label in range(prime):
                    if q[label] == -1:
                        q[label] = next(unused)
                b = [1 if r == plan['normalizer'][0] else
                     int(variables[[j for j in range(3) if j != plan['normalizer'][0]].index(r)])
                     for r in range(3)]
                key = {'q': q, 'slopes': remaining_slopes[case].tolist(), 'intercepts': b}
                assert fits(key, relations, prime)
                return finish('COMPATIBLE', key=key, key_sha256=digest(key))
            counts['all_free_assignments_noninjective'] += 1
    assert sum(counts.values()) == total
    return finish('EXCLUDED', stop_reason='all slope triples exactly rejected; no unresolved case')


def oracle(relations, prime=5):
    for q in itertools.permutations(range(prime)):
        for pairs in relations:
            a, b = pairs[0]
            c, d = next((c, d) for c, d in pairs if c != a)
            slope = (q[d] - q[b]) * pow((q[c] - q[a]) % prime, -1, prime) % prime
            intercept = (q[b] - slope * q[a]) % prime
            if not slope or any((slope * q[x] + intercept - q[y]) % prime for x, y in pairs):
                break
        else:
            return True
    return False


def affine_key(rng, prime):
    return {'q': rng.sample(range(prime), prime),
            'slopes': [rng.randrange(1, prime) for _ in WINDOWS],
            'intercepts': [rng.randrange(prime) for _ in WINDOWS]}


def generate(key, sources, prime):
    inverse = {v: i for i, v in enumerate(key['q'])}
    return [[(x, inverse[(a * key['q'][x] + b) % prime]) for x in source]
            for a, b, source in zip(key['slopes'], key['intercepts'], sources)]


def small_gate():
    rng = random.Random(SEED + 1)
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
            assert result['status'] != 'COMPATIBLE' or fits(result['key'], relations, 5)
            counts[f'{"planted" if planted else "arbitrary"}:{result["status"]}'] += 1
    return dict(counts)


def sparse_plant(lengths, seed):
    rng = random.Random(seed)
    key = affine_key(rng, 83)
    while True:
        corpus = {}
        for name in NAMES:
            seq = []
            for _ in range(lengths[name]):
                value = rng.randrange(83)
                while seq and value == seq[-1]:
                    value = rng.randrange(83)
                seq.append(value)
            corpus[name] = seq
        sources = [corpus[left][start:start + length] for left, start, _, _, length in WINDOWS]
        relations = generate(key, sources, 83)
        for (_, _, right, start, length), pairs in zip(WINDOWS, relations):
            corpus[right][start:start + length] = [b for _, b in pairs]
        if any(a == b for seq in corpus.values() for a, b in zip(seq, seq[1:])):
            continue
        if len({v for seq in corpus.values() for v in seq}) != 83:
            continue
        validate(corpus)
        assert extract(corpus) == relations
        return corpus, key


def permute(corpus, seed, per_panel=False):
    rng = random.Random(seed)
    fixed = set(corpus['E1'][1:25]) | {66, 5} if per_panel else set()
    movable = [v for v in range(83) if v not in fixed]
    common = rng.sample(range(83), 83)
    result = {}
    for name in NAMES:
        mapping = common
        if per_panel:
            mapping = list(range(83))
            for old, new in zip(movable, rng.sample(movable, len(movable))):
                mapping[old] = new
        result[name] = [mapping[v] for v in corpus[name]]
    validate(result)
    extract(result)
    return result


def main():
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    output = ROOT / 'results/exact_affine.json'
    report = {
        'schema': 'eyes-exact-common-affine-v1', 'prime': 83, 'windows': WINDOWS,
        'coordinates': 'zero-based, header-inclusive, half-open',
        'total_symbols_loaded': 1036, 'corpus_lengths': lengths, 'seed': SEED,
        'numpy_version': np.__version__, 'budget': {'batch': BATCH,
            'assignments_per_fit': ASSIGNMENT_LIMIT, 'seconds_per_fit': SECONDS_LIMIT,
            'slopes_per_fit': 82 ** 3},
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'data/relations.json', Path(__file__),
            Path(__file__).with_name('PROTOCOL.md'))},
        'limitations': ['All real window cells used for compatibility, no real predictive holdout.',
            'Previously inspected corpus and alignments; no historical key, language or plaintext claimed.',
            'A witness proves only common-affine compatibility of these specified window relations.',
            'EXCLUDED is not final until independent field verification; UNKNOWN is not exclusion.',
            'Controls preserve within-panel structure and common openings, not every cross-panel literal run.'],
        'gate_passed': False, 'run_status': 'calibrating',
    }

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    report['small_field_gate'] = small_gate()
    print('Tiny exhaustive gate:', report['small_field_gate'], flush=True)
    save()
    report['dense_predictive_recovery'] = []
    for seed in range(4):
        rng = random.Random(SEED + 100 + seed)
        key = affine_key(rng, 83)
        sources = [rng.sample(range(83), 83) for _ in WINDOWS]
        relations = generate(key, sources, 83)
        training = [pairs[:2 * len(pairs) // 3] for pairs in relations]
        result = solve(training)
        # Freeze the first returned key before the suffix check.
        predicted = result['status'] == 'COMPATIBLE' and fits(result['key'], relations, 83)
        report['dense_predictive_recovery'].append(dict(result, frozen_suffix_pass=predicted,
                                                       planted_key_sha256=digest(key)))
        save()
        print('Dense recovery', seed, result['status'], 'suffix=', predicted, flush=True)
        if not predicted:
            report.update(run_status='capability gate failed', gate_failure='dense planted recovery/prediction')
            save()
            return
    report['sparse_overlap_recovery'] = []
    for seed in range(8):
        synthetic, key = sparse_plant(lengths, SEED + 200 + seed)
        result = solve(extract(synthetic))
        report['sparse_overlap_recovery'].append(dict(result, synthetic_corpus_sha256=digest(synthetic),
                                                     planted_key_sha256=digest(key)))
        save()
        print('Sparse recovery', seed, result['status'], 'seconds=', result.get('seconds'), flush=True)
        if result['status'] != 'COMPATIBLE':
            report.update(run_status='capability gate failed', gate_failure='sparse planted recovery')
            save()
            return
    report.update(gate_passed=True, run_status='real and controls')
    report['real'] = solve(extract(corpus))
    print('Real:', {k: v for k, v in report['real'].items() if k != 'key'}, flush=True)
    save()
    invariant = permute(corpus, SEED + 300)
    report['global_relabeling_check'] = solve(extract(invariant))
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
        print('Control', seed, result['status'], 'seconds=', result.get('seconds'), flush=True)
        save()
    report['run_status'] = 'finished; independent audit still required'
    save()
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
