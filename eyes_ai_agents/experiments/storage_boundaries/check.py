"""Independent power-sum partition audit; no runner/core imports."""
import hashlib
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def source():
    path = ROOT / 'experiments/input_provenance/resources/xkeeper.php'
    body = path.read_text().split('function get_message($id) {', 1)[1]
    blocks = body.split('$num++;')
    assert len(blocks) == 9
    result = {}
    for name, block in zip(NAMES, blocks):
        matches = re.findall(r'\$message\[\$num\]\[\]\s*=\s*\[([^\]]+)\]', block)
        assert len(matches) == block.count('$message[$num][]')
        pairs = [[int(part.strip(), 16) for part in match.split(',')] for match in matches]
        assert all(len(pair) == 2 for pair in pairs)
        result[name] = [pair[0] + pair[1] * 4294967296 for pair in pairs]
    return result


def make_streams(corpus, sizes):
    result = {}
    for name in NAMES:
        rows, position = [], 0
        for r in range(0, len(sizes[name]), 2):
            a, b = sizes[name][r:r + 2]
            assert (a + b) % 3 == 0
            top, bottom = [None] * a, [None] * b
            count = (a + b) // 3
            for index in range(count):
                value = corpus[name][position]
                position += 1
                first, remainder = divmod(value, 25)
                second, third = divmod(remainder, 5)
                offset = 3 * (index // 2)
                if index % 2 == 0:
                    top[offset:offset + 2] = [first, second]
                    bottom[offset] = third
                else:
                    bottom[offset + 2], bottom[offset + 1], top[offset + 2] = first, second, third
            assert all(type(digit) is int for digit in top + bottom)
            rows.extend((top, bottom))
        assert position == len(corpus[name])
        result[name] = sum([row + [5] for row in rows], [])
    return result


def enumerate_chunks(tokens, model):
    # Independently compute every trial chunk via powers of seven. No streaming
    # integer/power update and no expected source lengths choose a boundary.
    left, right, chunks = 0, len(tokens), []
    while left < right:
        best = None
        for length in range(1, right - left + 1):
            start = left if model['direction'] == 'left' else right - length
            digits = tokens[start:start + length]
            value = sum((token + 1) * 7 ** (length - i) for i, token in enumerate(digits))
            if value > model['cap']:
                break
            best = value, length
        assert best is not None
        chunks.append(best)
        if model['direction'] == 'left':
            left += best[1]
        else:
            right -= best[1]
    if model['direction'] == 'right':
        chunks.reverse()
    return {'words': [value for value, _ in chunks], 'lengths': [length for _, length in chunks]}


def decode(words):
    result, lengths = [], []
    for word in words:
        digits = []
        while word:
            digits.insert(0, word % 7)
            word //= 7
        assert digits[-1] == 0 and all(1 <= digit <= 6 for digit in digits[:-1])
        result.extend(digit - 1 for digit in digits[:-1])
        lengths.append(len(digits) - 1)
    return result, lengths


def assess(tokens, table, models, train, test, boundary_only=False):
    matched = {}
    for key, model in models.items():
        matched[key] = []
        for name in NAMES:
            prediction = enumerate_chunks(tokens[name], model)
            expected = decode(table[name])[1] if boundary_only else table[name]
            actual = prediction['lengths'] if boundary_only else prediction['words']
            if expected == actual:
                matched[key].append(name)
    survivors = [key for key in models if all(name in matched[key] for name in train)]
    successes = [key for key in survivors if all(name in matched[key] for name in test)]
    return {'training_survivors': survivors, 'evaluation_exact_matches': successes,
            'matching_panels_by_model': matched}


def compare_fields(expected, actual):
    assert all(expected[key] == value for key, value in actual.items())


def main():
    path = ROOT / 'results/storage_boundaries.json'
    report = json.loads(path.read_text())
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    models = {f'{direction}_{bits}': {'direction': direction, 'cap': 2 ** bits - 1}
              for direction in ('left', 'right') for bits in (63, 64)}
    assert models == report['models'] and digest(models) == report['parameters_sha256']
    train, test = ('E1', 'W1'), NAMES[2:]
    assert list(train) == report['training_panels'] and list(test) == report['evaluation_panels']
    sizes = {}
    text = (ROOT / 'data/raw/messages.txt').read_text(encoding='utf-8')
    matches = re.findall(r'Message \d+ \((East|West) (\d+)\)\n((?:[0-4]+5\n)+)', text)
    for side, index, block in matches:
        sizes[side[0] + index] = [len(row) - 1 for row in block.splitlines()]
    assert len(matches) == 9 and sizes == report['row_lengths']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())
    assert corpus['schema'] == 'eyes-full-ciphertext-v1'
    corpus = corpus['full']
    assert sum(map(len, corpus.values())) == 1036
    tokens = make_streams(corpus, sizes)
    assert tokens == report['canonical_token_streams']
    table = source()
    assert table == report['published_words']
    for name in NAMES:
        assert decode(table[name])[0] == tokens[name]
    for key, model in models.items():
        assert {name: enumerate_chunks(tokens[name], model) for name in NAMES} == report['predictions'][key]
    assert assess(tokens, table, models, train, test) == report['target']
    rng = random.Random(report['seed'])
    case = 0
    for planted, model in models.items():
        for index in range(8):
            payload = {name: sum([[rng.randrange(5) for _ in range(length)] + [5]
                                 for length in sizes[name]], []) for name in NAMES}
            expected = {name: enumerate_chunks(payload[name], model)['words'] for name in NAMES}
            for name in NAMES:
                assert decode(expected[name])[0] == payload[name]
            stored = report['planted_recoveries'][case]
            assert stored['planted'] == planted and stored['index'] == index
            assert stored['stream_sha256'] == digest(payload) and stored['table_sha256'] == digest(expected)
            found = assess(payload, expected, models, train, test)
            compare_fields(stored, found)
            assert planted in found['evaluation_exact_matches']
            case += 1
    assert case == len(report['planted_recoveries']) == 32
    mixed = {name: enumerate_chunks(tokens[name], models['left_63' if name == 'E1' else 'left_64'])['words']
             for name in NAMES}
    singles = {name: [(token + 1) * 7 for token in tokens[name]] for name in NAMES}
    for stored, expected in zip(report['negative_controls'], (mixed, singles)):
        assert stored['table_sha256'] == digest(expected)
        found = assess(tokens, expected, models, train, test)
        compare_fields(stored, found)
        assert not found['training_survivors']
    for index, stored in enumerate(report['global_renaming_boundary_controls']):
        permutation = list(range(83))
        rng.shuffle(permutation)
        assert stored['index'] == index and permutation == stored['global_permutation']
        renamed = {name: [permutation[value] for value in corpus[name]] for name in NAMES}
        payload = make_streams(renamed, sizes)
        assert stored['stream_sha256'] == digest(payload)
        compare_fields(stored, assess(payload, table, models, train, test, boundary_only=True))
    assert len(report['global_renaming_boundary_controls']) == 32
    selected = report['target']['evaluation_exact_matches']
    assert selected == ['left_64'] and report['status'] == 'EXACT_PACKING_RULE_MATCH'
    total = sum(map(len, table.values()))
    training_words = sum(len(table[name]) for name in train)
    audit = {'schema': 'eyes-storage-boundaries-independent-audit-v1',
        'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
        'independently_matched_words': total, 'training_words': training_words,
        'frozen_evaluation_words': total - training_words, 'planted_recoveries': case,
        'negative_controls': 2, 'global_renaming_boundary_controls': 32,
        'matching_model': selected[0], 'scope': 'Serialization compatibility, not encryption or historical authorship.'}
    output = ROOT / 'results/storage_boundaries_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent power-sum maximal partitioning; all', total, 'words match left_64')
    print('Training words:', training_words, 'frozen evaluation words:', total - training_words)
    print('PASS: 32 planted recoveries, two negatives, 32 matched-budget boundary controls')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
