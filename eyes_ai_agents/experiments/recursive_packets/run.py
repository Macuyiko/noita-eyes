"""Bounded fixed-recipe decode; standard library, no fitted operation table."""
import hashlib
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus, validate

SEED = 2026102704
CAP = 42


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inverse_permutations():
    result = []
    for index in range(83):
        packets = []
        width, start = index + 1, 0
        while start < 83:
            packets.append(list(range(start, min(start + width, 83))))
            start += width
            width += 1
        permutation = [value for packet in reversed(packets) for value in packet]
        assert sorted(permutation) == list(range(83))
        inverse = [0] * 83
        for destination, source in enumerate(permutation):
            inverse[source] = destination
        assert inverse[index] == 82
        result.append(inverse)
    return result


INVERSE = inverse_permutations()


def decode(sequence, key, stop_at_cap=False):
    a, b = key
    inverse_a = pow(a, -1, 83)
    positions = [inverse_a * (card - b) % 83 for card in range(83)]
    output = []
    for position, card in enumerate(sequence):
        rank = positions[card]
        if stop_at_cap and rank >= CAP:
            return output, [position, rank]
        output.append(rank)
        inverse = INVERSE[rank]
        positions = [inverse[old] for old in positions]
    return output, None


def recursive_shuffle(deck, width):
    """Separate forward implementation: direct recursion on actual card lists."""
    if len(deck) <= width:
        return deck
    return recursive_shuffle(deck[width:], width + 1) + deck[:width]


def encode(indices, key):
    a, b = key
    deck = [(a * position + b) % 83 for position in range(83)]
    output = []
    for rank in indices:
        assert 0 <= rank < 83
        output.append(deck[rank])
        deck = recursive_shuffle(deck, rank + 1)
    return output


def fit(corpus):
    training = {name: corpus[name][:2 * len(corpus[name]) // 3] for name in NAMES}
    survivors, rejections = [], []
    cells = Counter()
    for a in range(1, 83):
        for b in range(83):
            key = [a, b]
            for panel, name in enumerate(NAMES):
                _, failure = decode(training[name], key, stop_at_cap=True)
                if failure is not None:
                    position, rank = failure
                    rejections.append([a, b, panel, position, rank])
                    cells[(name, position)] += 1
                    break
            else:
                survivors.append(key)
    assert len(survivors) + len(rejections) == 6806
    result = {
        'status': 'COMPATIBLE_ON_TRAINING' if survivors else 'EXCLUDED_IN_STATED_SCOPE',
        'keys_examined': 6806, 'training_cells': sum(map(len, training.values())),
        'training_survivors': survivors, 'rejected_keys': len(rejections),
        'ordered_rejection_transcript_sha256': digest(rejections),
        'first_failure_coordinate_counts': [
            {'panel': name, 'position': position, 'keys': count}
            for (name, position), count in sorted(cells.items())],
        'frozen_evaluation': {'status': 'NOT_AVAILABLE', 'reason': 'no training survivor'},
    }
    if survivors:
        key = survivors[0][:]
        decoded = {name: decode(corpus[name], key)[0] for name in NAMES}
        failures = [[name, position, rank] for name in NAMES
                    for position, rank in enumerate(decoded[name])
                    if position >= len(training[name]) and rank >= CAP]
        for name in NAMES:
            assert encode(decoded[name], key) == corpus[name]
        result['frozen_evaluation'] = {
            'status': 'CAP_PASS' if not failures else 'CAP_FAIL', 'key': key, 'key_sha256': digest(key),
            'suffix_cells': sum(len(corpus[name]) - len(training[name]) for name in NAMES),
            'failures': failures, 'decoded_ranks': decoded,
            'interpretation': 'Numeric rank/cap check only; no plaintext meaning established.',
        }
    return result


def calibration(lengths):
    # Independently confirm every packet permutation using direct recursion.
    for rank in range(83):
        shuffled = recursive_shuffle(list(range(83)), rank + 1)
        assert sorted(shuffled) == list(range(83)) and shuffled[-1] == rank
        assert all(INVERSE[rank][card] == shuffled.index(card) for card in range(83))
    reports = []
    for index in range(8):
        rng = random.Random(SEED + 100 + index)
        key = [rng.randrange(1, 83), rng.randrange(83)]
        while True:
            plaintext = {name: [rng.randrange(CAP) for _ in range(lengths[name])] for name in NAMES}
            synthetic = {name: encode(plaintext[name], key) for name in NAMES}
            if len({v for sequence in synthetic.values() for v in sequence}) == 83:
                break
        validate(synthetic)
        assert not any(a == b for seq in synthetic.values() for a, b in zip(seq, seq[1:]))
        result = fit(synthetic)
        frozen = result['frozen_evaluation']
        passed = (result['training_survivors'] == [key] and frozen['status'] == 'CAP_PASS'
                  and frozen['decoded_ranks'] == plaintext)
        transformed_key = [(7 * key[0]) % 83, (7 * key[1] + 13) % 83]
        for name in NAMES:
            transformed = [(7 * value + 13) % 83 for value in synthetic[name]]
            assert decode(transformed, transformed_key)[0] == plaintext[name]
        reports.append({'seed': SEED + 100 + index, 'passed': passed,
                        'key': key, 'key_sha256': digest(key), 'synthetic_sha256': digest(synthetic),
                        'plaintext_ranks_sha256': digest(plaintext), 'fit': result})
        if not passed:
            return False, reports
    return True, reports


def permute(corpus, seed):
    permutation = random.Random(seed).sample(range(83), 83)
    return {name: [permutation[value] for value in corpus[name]] for name in NAMES}


def main():
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    output = ROOT / 'results/recursive_packets.json'
    report = {
        'schema': 'eyes-frozen-recursive-packets-v1', 'rank_cap': CAP, 'seed': SEED,
        'coordinates': 'zero-based, header-inclusive, half-open',
        'total_symbols_loaded': 1036, 'lengths': lengths, 'initial_key_count': 6806,
        'initial_key_bits': math.log2(6806),
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), Path(__file__).with_name('PROTOCOL.md'))},
        'limitations': ['Recipe from a public practice-puzzle account, not authenticated Noita author evidence.',
            'Affine initial deck and 42-rank cap are explicit restrictions, not facts about Noita.',
            'Previously inspected corpus; prefix/suffix split is retrospective.',
            'Decoded numeric ranks and exact replay alone would not establish meaningful plaintext.',
            'Global-permutation control counts are descriptive, not discovery significance.'],
    }
    passed, plants = calibration(lengths)
    report.update(gate_passed=passed, synthetic_recovery=plants)
    if passed:
        report['real'] = fit(corpus)
        affine = {name: [(7 * v + 13) % 83 for v in corpus[name]] for name in NAMES}
        invariant = fit(affine)
        assert invariant['status'] == report['real']['status']
        report['affine_global_invariance'] = invariant
        report['global_permutation_controls'] = [dict(fit(control), corpus_sha256=digest(control))
            for control in (permute(corpus, SEED + 400 + i) for i in range(32))]
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Frozen synthetic key recovery:', len(plants), 'passed=', passed)
    if passed:
        print('Real:', {k: v for k, v in report['real'].items()
                        if k not in ('first_failure_coordinate_counts', 'training_survivors')})
        print('Control statuses:', dict(Counter(row['status'] for row in report['global_permutation_controls'])))
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output))


if __name__ == '__main__':
    main()
