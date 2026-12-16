"""Exact, narrowly scoped common-cycle obstruction; see PROTOCOL.md."""
import hashlib
import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus, partial_bijection, validate

WINDOWS = (
    ('E2', 39, 'E2', 74, 32),
    ('E4', 57, 'E5', 58, 33),
    ('E4', 68, 'W4', 71, 34),
)
BUDGET = 1024
SEED = 2026102701


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def extract(corpus):
    relations = []
    for left, start, right, other, length in WINDOWS:
        a = corpus[left][start:start + length]
        b = corpus[right][other:other + length]
        assert len(a) == len(b) == length
        assert partial_bijection(a, b) is not None
        relations.append(list(zip(a, b)))
    return relations


def equations(relations, prime):
    rows, descriptors = [], []
    width = prime + len(relations)
    for relation, pairs in enumerate(relations):
        seen = set()
        for offset, (a, b) in enumerate(pairs):
            if (a, b) in seen:
                continue
            seen.add((a, b))
            row = [0] * width
            row[a] -= 1
            row[b] += 1
            row[prime + relation] -= 1
            rows.append([v % prime for v in row])
            descriptors.append({'relation': relation, 'offset': offset, 'left': a, 'right': b})
    return rows, descriptors


def rref(rows, prime):
    """Row reduction with exact provenance for every elementary operation."""
    matrix = [row[:] for row in rows]
    count = len(matrix)
    transform = [[int(i == j) for j in range(count)] for i in range(count)]
    pivots = []
    if not count:
        return matrix, transform, pivots
    rank = 0
    for column in range(len(matrix[0])):
        pivot = next((i for i in range(rank, count) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        transform[rank], transform[pivot] = transform[pivot], transform[rank]
        inverse = pow(matrix[rank][column], -1, prime)
        matrix[rank] = [v * inverse % prime for v in matrix[rank]]
        transform[rank] = [v * inverse % prime for v in transform[rank]]
        for i in range(count):
            if i == rank or not matrix[i][column]:
                continue
            factor = matrix[i][column]
            matrix[i] = [(a - factor * b) % prime for a, b in zip(matrix[i], matrix[rank])]
            transform[i] = [(a - factor * b) % prime for a, b in zip(transform[i], transform[rank])]
        pivots.append(column)
        rank += 1
        if rank == count:
            break
    return matrix[:rank], transform[:rank], pivots


def check_certificate(certificate, prime, relation_count):
    """Independent summation: no elimination, nullspace or inferred map entries."""
    total = [0] * (prime + relation_count)
    for term in certificate['terms']:
        coefficient = term['coefficient']
        total[term['left']] -= coefficient
        total[term['right']] += coefficient
        total[prime + term['relation']] -= coefficient
    a, b = certificate['forced_equal_labels']
    expected = [0] * len(total)
    expected[a], expected[b] = 1, -1
    return all((a - b) % prime == 0 for a, b in zip(total, expected))


def key_fits(key, relations, prime):
    q, shifts = key['q'], key['shifts']
    return (sorted(q) == list(range(prime))
            and len(shifts) == len(relations)
            and all((q[b] - q[a] - shifts[r]) % prime == 0
                    for r, pairs in enumerate(relations) for a, b in pairs))


def solve(relations, prime=83, seed=SEED):
    rows, descriptors = equations(relations, prime)
    reduced, transform, pivots = rref(rows, prime)
    width = prime + len(relations)
    free = [i for i in range(width) if i not in pivots]
    free_lookup = {v: i for i, v in enumerate(free)}
    pivot_lookup = {v: i for i, v in enumerate(pivots)}
    signatures = []
    for variable in range(width):
        if variable in free_lookup:
            signatures.append(tuple(int(i == free_lookup[variable]) for i in range(len(free))))
        else:
            row = reduced[pivot_lookup[variable]]
            signatures.append(tuple(-row[i] % prime for i in free))
    result = {'equations': len(rows), 'rank': len(pivots), 'nullity': len(free)}
    known = {}
    for label in range(prime):
        signature = signatures[label]
        if signature not in known:
            known[signature] = label
            continue
        a, b = known[signature], label
        residual = [0] * width
        residual[a], residual[b] = 1, -1
        combination = [0] * len(rows)
        for row, weights, pivot in zip(reduced, transform, pivots):
            factor = residual[pivot] % prime
            residual = [(x - factor * y) % prime for x, y in zip(residual, row)]
            combination = [(x + factor * y) % prime for x, y in zip(combination, weights)]
        assert not any(residual)
        certificate = {
            'forced_equal_labels': [a, b],
            'terms': [dict(descriptor, coefficient=coefficient)
                      for descriptor, coefficient in zip(descriptors, combination) if coefficient],
        }
        assert check_certificate(certificate, prime, len(relations))
        result.update(status='EXCLUDED', certificate=certificate,
                      certificate_sha256=digest(certificate), certificate_verified=True)
        return result
    rng = random.Random(seed)
    for attempt in range(BUDGET):
        parameters = [rng.randrange(prime) for _ in free]
        values = [sum(a * b for a, b in zip(signature, parameters)) % prime
                  for signature in signatures]
        if len(set(values[:prime])) != prime:
            continue
        key = {'q': values[:prime], 'shifts': values[prime:]}
        assert key_fits(key, relations, prime)
        result.update(status='COMPATIBLE', key=key, key_sha256=digest(key), samples=attempt + 1)
        return result
    result.update(status='UNKNOWN', samples=BUDGET)
    return result


def split(relations):
    return ([pairs[:2 * len(pairs) // 3] for pairs in relations],
            [pairs[2 * len(pairs) // 3:] for pairs in relations])


def experiment(relations, seed=SEED):
    training, evaluation = split(relations)
    fit = solve(training, seed=seed)
    prediction = {'status': 'NOT_AVAILABLE', 'cells': sum(map(len, evaluation))}
    if fit['status'] == 'COMPATIBLE':
        # Freeze q and shifts before looking at the evaluation pairs.
        key = fit['key']
        inverse = {value: label for label, value in enumerate(key['q'])}
        cells = []
        for relation, pairs in enumerate(evaluation):
            for offset, (a, observed) in enumerate(pairs, len(training[relation])):
                predicted = inverse[(key['q'][a] + key['shifts'][relation]) % 83]
                cells.append({'relation': relation, 'offset': offset,
                              'predicted': predicted, 'observed': observed})
        correct = sum(cell['predicted'] == cell['observed'] for cell in cells)
        prediction.update(status='PASS' if correct == len(cells) else 'FAIL',
                          correct=correct, frozen_key_sha256=fit['key_sha256'], cells_detail=cells)
    return {'training': fit, 'retrospective_prediction': prediction,
            'full_window_diagnostic': solve(relations, seed=seed)}


def compact(result):
    answer = {}
    for label in ('training', 'full_window_diagnostic'):
        answer[label] = {k: v for k, v in result[label].items() if k not in ('certificate', 'key')}
        if 'certificate' in result[label]:
            answer[label]['forced_equal_labels'] = result[label]['certificate']['forced_equal_labels']
    answer['retrospective_prediction'] = {
        k: v for k, v in result['retrospective_prediction'].items() if k != 'cells_detail'}
    return answer


def exhaustive(relations, prime):
    for q in itertools.permutations(range(prime)):
        shifts = []
        for pairs in relations:
            values = {(q[b] - q[a]) % prime for a, b in pairs}
            if len(values) > 1:
                break
            shifts.append(next(iter(values), 0))
        else:
            return {'q': list(q), 'shifts': shifts}
    return None


def calibrate_small():
    rng = random.Random(SEED + 1)
    counts = Counter()
    for planted in (False, True):
        for _ in range(32):
            q = rng.sample(range(5), 5)
            inverse = {v: i for i, v in enumerate(q)}
            relations = []
            for _ in range(3):
                shift = rng.randrange(5)
                relation = []
                for a in rng.sample(range(5), rng.randrange(2, 6)):
                    b = inverse[(q[a] + shift) % 5] if planted else rng.randrange(5)
                    relation.append((a, b))
                relations.append(relation)
            oracle = exhaustive(relations, 5)
            result = solve(relations, prime=5)
            if result['status'] == 'EXCLUDED':
                assert oracle is None
            if result['status'] == 'COMPATIBLE':
                assert oracle is not None and key_fits(result['key'], relations, 5)
            if planted:
                assert oracle is not None and result['status'] != 'EXCLUDED'
            counts[f'{"planted" if planted else "arbitrary"}:{result["status"]}'] += 1
    return dict(counts)


def calibrate_dense():
    rows = []
    for seed in range(16):
        rng = random.Random(SEED + 100 + seed)
        q = rng.sample(range(83), 83)
        inverse = {v: i for i, v in enumerate(q)}
        relations = []
        for shift in (3, 7, 11):
            labels = rng.sample(range(83), 83)
            relations.append([(a, inverse[(q[a] + shift) % 83]) for a in labels])
        result = experiment(relations)
        assert result['training']['status'] == 'COMPATIBLE'
        assert result['retrospective_prediction']['status'] == 'PASS'
        # Independently verify equality up to the affine gauge q' = alpha*q+beta.
        recovered = result['training']['key']['q']
        alpha = (recovered[1] - recovered[0]) * pow((q[1] - q[0]) % 83, -1, 83) % 83
        beta = (recovered[0] - alpha * q[0]) % 83
        assert alpha and all((alpha * a + beta - b) % 83 == 0 for a, b in zip(q, recovered))
        rows.append(compact(result))
    return rows


def planted_corpus(lengths, seed):
    rng = random.Random(seed)
    q = rng.sample(range(83), 83)
    inverse = {v: i for i, v in enumerate(q)}
    shifts = [rng.randrange(1, 83) for _ in WINDOWS]
    while True:
        corpus = {}
        for name in NAMES:
            sequence = []
            for _ in range(lengths[name]):
                value = rng.randrange(83)
                while sequence and value == sequence[-1]:
                    value = rng.randrange(83)
                sequence.append(value)
            corpus[name] = sequence
        # Sources are E2/E4 only; destinations do not overwrite either source.
        for r, (left, start, right, other, length) in enumerate(WINDOWS):
            corpus[right][other:other + length] = [
                inverse[(q[a] + shifts[r]) % 83] for a in corpus[left][start:start + length]]
        if any(a == b for seq in corpus.values() for a, b in zip(seq, seq[1:])):
            continue
        if len({v for seq in corpus.values() for v in seq}) != 83:
            continue
        validate(corpus)
        key = {'q': q, 'shifts': shifts}
        assert key_fits(key, extract(corpus), 83)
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
    assert sum(map(len, corpus.values())) == 1036
    historical = json.loads((ROOT / 'data/relations.json').read_text())['windows']
    assert all(list(window) in historical for window in WINDOWS)
    lengths = {name: len(corpus[name]) for name in NAMES}
    report = {
        'schema': 'eyes-common-hidden-cycle-v1', 'prime': 83,
        'coordinates': 'zero-based, header-inclusive, half-open',
        'model': 'q(right)-q(left)=shift_r mod 83; q is one common bijection',
        'corpus_lengths': lengths, 'total_symbols_loaded': 1036,
        'windows': WINDOWS, 'sampling_budget_per_fit': BUDGET, 'seed': SEED,
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'data/relations.json', Path(__file__),
            Path(__file__).with_name('PROTOCOL.md'))},
        'limitations': [
            'Retrospective, previously inspected data and alignments; not a blind historical holdout.',
            'Each exclusion concerns ONLY one common 83-cycle and the stated constant-window constraints.',
            'UNKNOWN means bounded witness sampling failed, not infeasibility.',
            'Control rejection frequencies are sensitivity diagnostics, not significance or source evidence.',
            'No plaintext, encryption key or complete mechanism is recovered by this experiment.',
        ],
    }
    report['small_field_exhaustive_calibration'] = calibrate_small()
    report['dense_planted_recovery'] = calibrate_dense()
    sparse = []
    for seed in range(16):
        synthetic, key = planted_corpus(lengths, SEED + 200 + seed)
        result = experiment(extract(synthetic))
        assert result['training']['status'] != 'EXCLUDED'
        assert result['full_window_diagnostic']['status'] != 'EXCLUDED'
        sparse.append(dict(compact(result), planted_key_sha256=digest(key),
                           synthetic_corpus_sha256=digest(synthetic)))
    report['sparse_overlap_preserving_plants'] = sparse
    real = experiment(extract(corpus))
    report['real'] = real
    invariant = experiment(extract(permute(corpus, SEED + 300)))
    for phase in ('training', 'full_window_diagnostic'):
        assert invariant[phase]['status'] == real[phase]['status']
        assert invariant[phase]['rank'] == real[phase]['rank']
    report['global_relabeling_invariance_check'] = compact(invariant)
    controls = []
    for seed in range(32):
        control = permute(corpus, SEED + 400 + seed, per_panel=True)
        for name in NAMES:
            assert control[name][1:3] == corpus[name][1:3]
        for name in ('E1', 'W1', 'E2'):
            assert control[name][1:25] == corpus[name][1:25]
        result = experiment(extract(control))
        controls.append(dict(compact(result), corpus_sha256=digest(control)))
    report['per_panel_specificity_controls'] = controls
    output = ROOT / 'results/cyclic_relabeling.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Small-field oracle:', report['small_field_exhaustive_calibration'])
    print('Dense planted recovery: 16/16 frozen predictions and affine-gauge recovery passed')
    print('Sparse plants:', dict(Counter(row['full_window_diagnostic']['status'] for row in sparse)))
    print('Real:', json.dumps(compact(real), sort_keys=True))
    print('Specificity controls:', dict(Counter(row['full_window_diagnostic']['status'] for row in controls)))
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output))


if __name__ == '__main__':
    main()
