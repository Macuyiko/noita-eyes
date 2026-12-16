"""Search only observed partial paths for exact common-affine contradictions."""
import hashlib
import itertools
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus, partial_bijection, validate

WINDOWS = (('E2', 39, 'E2', 74, 32), ('E4', 57, 'E5', 58, 33),
           ('E4', 68, 'W4', 71, 34))
SEED = 2026102702
MAX_LENGTH = 4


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


def maps_from_pairs(relations):
    maps = {}
    for i, pairs in enumerate(relations, 1):
        forward, inverse = {}, {}
        for a, b in pairs:
            assert a not in forward or forward[a] == b
            assert b not in inverse or inverse[b] == a
            forward[a], inverse[b] = b, a
        maps[i], maps[-i] = forward, inverse
    return maps


def words():
    yield ()
    alphabet = (-3, -2, -1, 1, 2, 3)
    for length in range(1, MAX_LENGTH + 1):
        for word in itertools.product(alphabet, repeat=length):
            if all(a != -b for a, b in zip(word, word[1:])):
                yield word


def follow(word, start, maps):
    value = start
    for generator in word:
        if value not in maps[generator]:
            return None
        value = maps[generator][value]
    return value


def check_local(certificate, relations):
    maps = maps_from_pairs(relations)
    seen = set()
    for index, row in enumerate(certificate['inputs']):
        start = row['input']
        assert start not in seen
        seen.add(start)
        a = follow(certificate['word_left'], start, maps)
        b = follow(certificate['word_right'], start, maps)
        assert a is not None and b is not None
        assert (a, b) == (row['out_left'], row['out_right'])
        assert (a == b) == (index < 2)
    assert len(seen) == 3


def scan(relations, prime=83):
    maps = maps_from_pairs(relations)
    candidates, known = [], set()
    enumerated = 0
    for word in words():
        enumerated += 1
        partial = {}
        for start in range(prime):
            output = follow(word, start, maps)
            if output is not None:
                partial[start] = output
        signature = tuple(sorted(partial.items()))
        if signature in known:
            continue
        known.add(signature)
        candidates.append((word, partial))
    assert enumerated == 937
    result = {'word_length_budget': MAX_LENGTH, 'words_enumerated': enumerated,
              'distinct_observed_partial_maps': len(candidates)}
    # Pair-index by first agreement; a second agreement triggers one full
    # comparison on the observed common domain. No completion is attempted.
    first_agreement, checked = {}, set()
    for start in range(prime):
        buckets = defaultdict(list)
        for i, (_, partial) in enumerate(candidates):
            if start in partial:
                buckets[partial[start]].append(i)
        for output in sorted(buckets):
            for i, j in itertools.combinations(buckets[output], 2):
                pair = i, j
                if pair in checked:
                    continue
                if pair not in first_agreement:
                    first_agreement[pair] = start
                    continue
                old = first_agreement.pop(pair)
                checked.add(pair)
                left, right = candidates[i][1], candidates[j][1]
                disagreement = next((x for x in sorted(left.keys() & right.keys())
                                     if left[x] != right[x]), None)
                if disagreement is None:
                    continue
                certificate = {
                    'word_left': list(candidates[i][0]),
                    'word_right': list(candidates[j][0]),
                    'word_convention': 'signed 1-based relation IDs, applied left to right',
                    'inputs': [{'input': x, 'out_left': left[x], 'out_right': right[x]}
                               for x in (old, start, disagreement)],
                }
                check_local(certificate, relations)
                result.update(status='EXCLUDED', certificate=certificate,
                              certificate_sha256=digest(certificate))
                return result
    result['status'] = 'UNKNOWN'
    return result


def experiment(relations):
    training = [pairs[:2 * len(pairs) // 3] for pairs in relations]
    return {'training': scan(training), 'full_window_diagnostic': scan(relations),
            'prediction': 'NONE: falsifier only; no numeric key was fitted or frozen'}


def compact(result):
    return {phase: {k: v for k, v in result[phase].items() if k != 'certificate'}
            for phase in ('training', 'full_window_diagnostic')}


def oracle(relations, prime=5):
    """Independent exhaustive label conjugacies, inferring each slope/intercept."""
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
    q = rng.sample(range(prime), prime)
    return {'q': q, 'slopes': [rng.randrange(1, prime) for _ in WINDOWS],
            'intercepts': [rng.randrange(prime) for _ in WINDOWS]}


def generate_relations(key, labels, prime):
    inverse = {v: i for i, v in enumerate(key['q'])}
    return [[(x, inverse[(a * key['q'][x] + b) % prime]) for x in source]
            for a, b, source in zip(key['slopes'], key['intercepts'], labels)]


def calibrate_small():
    rng = random.Random(SEED + 1)
    counts = Counter()
    for planted in (False, True):
        for _ in range(32):
            if planted:
                key = affine_key(rng, 5)
                labels = [rng.sample(range(5), rng.randrange(2, 6)) for _ in WINDOWS]
                relations = generate_relations(key, labels, 5)
            else:
                relations = []
                for _ in WINDOWS:
                    forward = rng.sample(range(5), 5)
                    relations.append([(x, forward[x]) for x in rng.sample(range(5), rng.randrange(2, 6))])
            possible = oracle(relations)
            result = scan(relations, 5)
            assert result['status'] != 'EXCLUDED' or not possible
            assert not planted or (possible and result['status'] == 'UNKNOWN')
            counts[f'{"planted" if planted else "arbitrary"}:{result["status"]}'] += 1
    return dict(counts)


def calibrate_dense():
    rows = []
    for seed in range(16):
        rng = random.Random(SEED + 100 + seed)
        key = affine_key(rng, 83)
        relations = generate_relations(key, [list(range(83))] * 3, 83)
        assert scan(relations)['status'] == 'UNKNOWN'
        base = relations[0]
        damaged = base[:]
        damaged[0], damaged[1] = (base[0][0], base[1][1]), (base[1][0], base[0][1])
        result = experiment([base, base, damaged])
        assert result['training']['status'] == result['full_window_diagnostic']['status'] == 'EXCLUDED'
        rows.append(compact(result))
    return rows


def sparse_plant(lengths, seed):
    rng = random.Random(seed)
    key = affine_key(rng, 83)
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
        sources = [corpus[left][start:start + length] for left, start, _, _, length in WINDOWS]
        relations = generate_relations(key, sources, 83)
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
    report = {
        'schema': 'eyes-common-affine-word-falsifier-v1', 'prime': 83,
        'coordinates': 'zero-based, header-inclusive, half-open',
        'model': 'one common conjugacy q; each relation is a nonzero-slope affine map over F83',
        'windows': WINDOWS, 'corpus_lengths': lengths, 'total_symbols_loaded': 1036,
        'seed': SEED, 'word_length_budget': MAX_LENGTH, 'word_count_budget': 937,
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'data/relations.json', Path(__file__),
            Path(__file__).with_name('PROTOCOL.md'))},
        'limitations': [
            'Previously inspected corpus and selected windows; retrospective checks, no blind target.',
            'A word certificate excludes only the stated common conjugated AGL(1,83) action.',
            'No certificate means UNKNOWN, not compatibility; no hidden key or plaintext is recovered.',
            'Control counts are specificity diagnostics, not a p-value or discovery criterion.',
            'Neither the training nor full-window falsifier is a frozen-key prediction.',
        ],
    }
    report['small_field_exhaustive_calibration'] = calibrate_small()
    report['dense_planted_violation_recovery'] = calibrate_dense()
    sparse = []
    for seed in range(16):
        synthetic, key = sparse_plant(lengths, SEED + 200 + seed)
        result = experiment(extract(synthetic))
        assert result['training']['status'] == result['full_window_diagnostic']['status'] == 'UNKNOWN'
        sparse.append(dict(compact(result), synthetic_corpus_sha256=digest(synthetic),
                           planted_key_sha256=digest(key)))
    report['sparse_overlap_preserving_plants'] = sparse
    real = experiment(extract(corpus))
    report['real'] = real
    invariant = experiment(extract(permute(corpus, SEED + 300)))
    for phase in ('training', 'full_window_diagnostic'):
        assert invariant[phase]['status'] == real[phase]['status']
    report['global_relabeling_invariance_check'] = compact(invariant)
    controls = []
    for seed in range(32):
        control = permute(corpus, SEED + 400 + seed, per_panel=True)
        for name in NAMES:
            assert control[name][1:3] == corpus[name][1:3]
        for name in ('E1', 'W1', 'E2'):
            assert control[name][1:25] == corpus[name][1:25]
        controls.append(dict(compact(experiment(extract(control))), corpus_sha256=digest(control)))
    report['per_panel_specificity_controls'] = controls
    output = ROOT / 'results/affine_compositions.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Small-field exhaustive calibration:', report['small_field_exhaustive_calibration'])
    print('Dense planted violation recovery: 16/16; no false rejection of 16 affine plants')
    print('Sparse overlap-preserving plants: 16/16 without false exclusion')
    print('Real:', json.dumps(real, sort_keys=True))
    print('Controls:', dict(Counter(row['full_window_diagnostic']['status'] for row in controls)))
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output))


if __name__ == '__main__':
    main()
