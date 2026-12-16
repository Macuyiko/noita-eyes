"""Four frozen serialization models. Not an encryption/key search."""
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus, parse_transcription

SEED = 2026102711
MODELS = {f'{direction}_{bits}': {'direction': direction, 'cap': 2 ** bits - 1}
          for direction in ('left', 'right') for bits in (63, 64)}
TRAIN = ('E1', 'W1')
TEST = tuple(name for name in NAMES if name not in TRAIN)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def source_table():
    path = ROOT / 'experiments/input_provenance/resources/xkeeper.php'
    metadata = json.loads((ROOT / 'results/input_provenance.json').read_text())
    assert sha(path) == metadata['cached_source_hashes']['xkeeper.php']
    text = path.read_text().split('function get_message($id) {', 1)[1]
    sections, index = [[]], 0
    pattern = r'\$num\+\+;|\$message\[\$num\]\[\]\s*=\s*\[\s*(0x[\da-f]+),\s*(0x[\da-f]+)\s*\];'
    for match in re.finditer(pattern, text):
        if match.group(1) is None:
            sections.append([])
            index += 1
        else:
            sections[index].append(int(match.group(1), 16) + (int(match.group(2), 16) << 32))
    assert len(sections) == 9 and sum(map(len, sections)) == text.count('$message[$num][]') == 150
    return dict(zip(NAMES, sections))


def layout():
    parsed, coords = parse_transcription()
    canonical = load_corpus()
    assert parsed == canonical
    sizes = {}
    for name in NAMES:
        row_count = 1 + max(row for triple in coords[name] for row, _ in triple)
        sizes[name] = [1 + max(column for triple in coords[name] for row, column in triple if row == r)
                       for r in range(row_count)]
    return canonical, coords, sizes


def streams(corpus, coords, sizes):
    result = {}
    for name in NAMES:
        rows = [[None] * length for length in sizes[name]]
        for value, points in zip(corpus[name], coords[name]):
            digits = (value // 25, value // 5 % 5, value % 5)
            for digit, (row, column) in zip(digits, points):
                assert rows[row][column] is None
                rows[row][column] = digit
        assert all(type(value) is int for row in rows for value in row)
        result[name] = [value for row in rows for value in row + [5]]
    return result


def pack(tokens, model):
    cap, reverse = model['cap'], model['direction'] == 'right'
    chunks, word, power = [], 0, 1
    length = 0
    for token in reversed(tokens) if reverse else tokens:
        digit = token + 1
        assert 1 <= digit <= 6
        candidate = digit * power + word if reverse else 7 * word + digit
        if candidate * 7 > cap:
            assert length > 0
            chunks.append((word * 7, length))
            word, power, length = digit, 7, 1
        else:
            word, power, length = candidate, power * 7, length + 1
    if length:
        chunks.append((word * 7, length))
    if reverse:
        chunks.reverse()
    return {'words': [word for word, _ in chunks], 'lengths': [length for _, length in chunks]}


def unpack(words):
    tokens, lengths = [], []
    for word in words:
        assert word % 7 == 0
        word //= 7
        digits = []
        while word:
            word, digit = divmod(word, 7)
            assert 1 <= digit <= 6
            digits.append(digit - 1)
        tokens.extend(reversed(digits))
        lengths.append(len(digits))
    return tokens, lengths


def evaluate(tokens, expected, boundary_only=False):
    predictions = {key: {name: pack(tokens[name], model) for name in NAMES} for key, model in MODELS.items()}
    field = 'lengths' if boundary_only else 'words'
    target = {name: unpack(expected[name])[1] if boundary_only else expected[name] for name in NAMES}
    selected = [key for key in MODELS if all(predictions[key][name][field] == target[name] for name in TRAIN)]
    passed = [key for key in selected if all(predictions[key][name][field] == target[name] for name in TEST)]
    return {'training_survivors': selected, 'evaluation_exact_matches': passed,
            'matching_panels_by_model': {key: [name for name in NAMES if predictions[key][name][field] == target[name]]
                                         for key in MODELS}}, predictions


def main():
    corpus, coords, sizes = layout()
    tokens = streams(corpus, coords, sizes)
    expected = source_table()
    for name in NAMES:
        assert unpack(expected[name])[0] == tokens[name]
    outcome, predictions = evaluate(tokens, expected)
    rng = random.Random(SEED)
    plants = []
    for planted in MODELS:
        for index in range(8):
            payload = {name: [value for length in sizes[name] for value in
                             [rng.randrange(5) for _ in range(length)] + [5]] for name in NAMES}
            table = {name: pack(payload[name], MODELS[planted])['words'] for name in NAMES}
            for name in NAMES:
                assert unpack(table[name])[0] == payload[name]
            found, _ = evaluate(payload, table)
            assert planted in found['evaluation_exact_matches']
            plants.append({'planted': planted, 'index': index, 'stream_sha256': digest(payload),
                           'table_sha256': digest(table), **found})
    # Explicit mixed-cap negative and deliberately one-digit-word negative.
    mixed = {name: pack(tokens[name], MODELS['left_63' if name == 'E1' else 'left_64'])['words'] for name in NAMES}
    singles = {name: [(token + 1) * 7 for token in tokens[name]] for name in NAMES}
    negatives = []
    for label, table in (('E1_left63_others_left64', mixed), ('one_token_per_word', singles)):
        found, _ = evaluate(tokens, table)
        assert not found['training_survivors']
        negatives.append({'construction': label, 'table_sha256': digest(table), **found})
    controls = []
    for index in range(32):
        permutation = list(range(83))
        rng.shuffle(permutation)
        renamed = {name: [permutation[value] for value in corpus[name]] for name in NAMES}
        payload = streams(renamed, coords, sizes)
        found, _ = evaluate(payload, expected, boundary_only=True)
        controls.append({'index': index, 'global_permutation': permutation, 'stream_sha256': digest(payload), **found})
    report = {'schema': 'eyes-storage-boundaries-v1', 'seed': SEED,
        'coordinates': 'corpus: zero-based, header-inclusive, half-open; storage token/word indexes separately named',
        'models': MODELS, 'parameters_sha256': digest(MODELS), 'training_panels': TRAIN, 'evaluation_panels': TEST,
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): sha(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'data/raw/messages.txt', ROOT / 'eyes.py',
            ROOT / 'results/input_provenance.json', ROOT / 'experiments/input_provenance/resources/xkeeper.php',
            Path(__file__), HERE / 'PROTOCOL.md')},
        'row_lengths': sizes, 'canonical_token_streams': tokens, 'published_words': expected,
        'predictions': predictions, 'target': outcome, 'planted_recoveries': plants,
        'negative_controls': negatives, 'global_renaming_boundary_controls': controls,
        'status': 'EXACT_PACKING_RULE_MATCH' if outcome['evaluation_exact_matches'] else 'NO_FIXED_RULE_MATCH',
        'limitations': ['All target data previously inspected; retrospective split, not an untouched historical holdout.',
            'Packing compatibility does not establish historical authorship, build origin or encryption.',
            'No mechanism, encryption key, plaintext or language recovered.',
            'A reconstructible word table does not exclude every conceivable covert channel.']}
    output = ROOT / 'results/storage_boundaries.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Target:', outcome)
    print('Planted recoveries:', len(plants), 'negative controls:', len(negatives))
    print('Boundary-control full matches:', sum(bool(item['evaluation_exact_matches']) for item in controls), '/ 32')
    print('Report SHA256:', sha(output))


if __name__ == '__main__':
    main()
