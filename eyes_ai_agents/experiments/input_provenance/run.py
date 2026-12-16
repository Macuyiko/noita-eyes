"""Public-artifact/data-layer verification; downloaded PHP is parsed, not run."""
import base64
import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.image_transcription.check import raw_reference, numeric

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
SEED = 2026102710
BLOB = '6f06d4ca0e213bf4ec6cc89d33f358957a5f32a0'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_blob_hash(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def table(source):
    body = source.split('function get_message($id) {', 1)[1]
    assert re.search(r'\$num\s*=\s*0\s*;', body)
    pattern = re.compile(r'\$num\+\+;|\$message\[\$num\]\[\]\s*=\s*\[\s*(0x[0-9a-fA-F]+)\s*,\s*(0x[0-9a-fA-F]+)\s*\]\s*;')
    sections, index, assignments = {0: []}, 0, 0
    for match in pattern.finditer(body):
        low, high = match.groups()
        if low is None:
            index += 1
            assert index not in sections
            sections[index] = []
        else:
            pair = [int(low, 16), int(high, 16)]
            assert all(0 <= value < 2 ** 32 for value in pair)
            sections[index].append(pair)
            assignments += 1
    assert assignments == body.count('$message[$num][]')
    assert set(sections) == set(range(9)) and all(sections.values())
    return {name: sections[index] for index, name in enumerate(NAMES)}


def direct_decode(pairs):
    """MSB-first ordinary base-7 expansion, no reversed source algorithm."""
    tokens, lengths, padding = [], [], []
    for low, high in pairs:
        value = low + (high << 32)
        assert 0 < value < 2 ** 64
        digits = []
        while value:
            value, remainder = divmod(value, 7)
            digits.append(remainder)
        digits.reverse()
        padding.append(digits.pop())
        assert padding[-1] == 0 and digits and all(1 <= digit <= 6 for digit in digits)
        tokens.extend(digit - 1 for digit in digits)
        lengths.append(len(digits))
    return tokens, lengths, padding


def published_order_decode(pairs):
    """Independent literal reverse-word / LSB / reverse-output arithmetic."""
    output = []
    for low, high in reversed(pairs):
        value = (high * 4294967296 + low) // 7
        assert value > 0
        while True:
            output.append(value % 7 - 1)
            value //= 7
            if value == 0:
                break
    return list(reversed(output))


def pack(tokens, sizes=None):
    if sizes is None:
        sizes = [min(21, len(tokens) - start) for start in range(0, len(tokens), 21)]
    output, position = [], 0
    for size in sizes:
        value = 0
        for token in tokens[position:position + size]:
            assert 0 <= token <= 5
            value = 7 * value + token + 1
        value *= 7
        assert 0 < value < 2 ** 64
        output.append([value & 0xffffffff, value >> 32])
        position += size
    assert position == len(tokens)
    return output


def rows_from_tokens(tokens):
    rows, row = [], []
    for token in tokens:
        if token == 5:
            assert row
            rows.append(''.join(map(str, row)))
            row = []
        else:
            assert 0 <= token <= 4
            row.append(token)
    assert not row
    return rows


def representations(image):
    rgb = image.convert('RGB')
    rgba = image.convert('RGBA')
    white = Image.alpha_composite(Image.new('RGBA', image.size, 'white'), rgba).convert('RGB')
    threshold = bytes(int(value < 128) for value in image.convert('L').tobytes())
    return {'rgb': (rgb.tobytes(), 3), 'white_composite': (white.tobytes(), 3), 'threshold_128': (threshold, 1)}


def image_comparison(local_path, public_path):
    local, public = Image.open(local_path), Image.open(public_path)
    result = {'local_size': list(local.size), 'public_size': list(public.size),
              'local_format': local.format, 'public_format': public.format,
              'local_mode': local.mode, 'public_mode': public.mode, 'representations': {}}
    a, b = representations(local), representations(public)
    for label, (first, channels) in a.items():
        second = b[label][0]
        same_size = local.size == public.size
        count = (sum(first[i:i + channels] != second[i:i + channels]
                     for i in range(0, len(first), channels)) if same_size else None)
        result['representations'][label] = {'equal': same_size and first == second, 'differing_pixels': count,
            'local_raster_sha256': hashlib.sha256(first).hexdigest(),
            'public_raster_sha256': hashlib.sha256(second).hexdigest()}
    return result


def controls(token_count):
    rng = random.Random(SEED)
    random_cases = []
    assert 7 ** 22 - 7 < 2 ** 64
    for index in range(32):
        tokens = [rng.randrange(6) for _ in range(token_count)]
        encoded = pack(tokens)
        assert direct_decode(encoded)[0] == published_order_decode(encoded) == tokens
        random_cases.append({'index': index, 'tokens': len(tokens), 'sha256': digest(tokens), 'words': len(encoded)})
    focused = []
    for digit in (4, 0):
        rows = [str(digit) * 3, str(digit) * 3]
        tokens = [int(value) for row in rows for value in row + '5']
        assert direct_decode(pack(tokens))[0] == published_order_decode(pack(tokens)) == tokens
        value = 25 * digit + 5 * digit + digit
        focused.append({'glyph_rows': rows, 'triangle_values': [value, value],
            'exceeds_82': value > 82, 'adjacent_identical_triangles': True, 'roundtrip_exact': True})
    return {'random_payload_recoveries': random_cases, 'focused_capacity_counterexamples': focused,
            'safe_maximum_21_digit_word': 7 ** 22 - 7,
            'interpretation': 'Codec capacity/recovery only, NOT a cryptanalytic null or plaintext evidence.'}


def main():
    directory = HERE / 'resources'
    receipt_path = directory / 'receipt.json'
    receipt = json.loads(receipt_path.read_text())
    failures = {name: item for name, item in receipt['sources'].items() if item.get('status') == 'HTTP_FAILURE'}
    for name, item in receipt['sources'].items():
        if name not in failures:
            assert file_hash(directory / name) == item['sha256'], name
    source = (directory / 'xkeeper.php').read_bytes()
    mirror_api = json.loads((directory / 'mirror_blob.json').read_text())
    mirror = base64.b64decode(mirror_api['content'])
    assert git_blob_hash(source) == git_blob_hash(mirror) == mirror_api['sha'] == BLOB
    assert source == mirror
    metadata = json.loads((directory / 'gist_metadata.json').read_text())
    gist_file = metadata['files']['noita-eyes.php']
    assert not gist_file['truncated'] and gist_file['content'].encode('utf-8') == source
    pairs = table(source.decode('utf-8'))
    rows, messages = {}, {}
    total_tokens, total_words, all_lengths = 0, 0, Counter()
    for name in NAMES:
        tokens, sizes, padding = direct_decode(pairs[name])
        assert tokens == published_order_decode(pairs[name])
        assert pack(tokens, sizes) == pairs[name]
        rows[name] = rows_from_tokens(tokens)
        messages[name] = {'word_count': len(pairs[name]), 'payload_lengths': sizes,
                         'discarded_low_base7_digits': padding, 'tokens': len(tokens),
                         'row_delimiters': tokens.count(5), 'glyphs': sum(map(len, rows[name])),
                         'token_stream_sha256': digest(tokens), 'exact_original_pair_roundtrip': True}
        total_tokens += len(tokens)
        total_words += len(pairs[name])
        all_lengths.update(sizes)
    assert rows == raw_reference()
    values, _ = numeric(rows)
    canonical = json.loads((ROOT / 'data/corpus.json').read_text())
    assert canonical['schema'] == 'eyes-full-ciphertext-v1'
    assert values == canonical['full'] and sum(map(len, values.values())) == 1036
    report = {'schema': 'eyes-public-input-provenance-v1',
        'coordinates': 'corpus: zero-based, header-inclusive, half-open; word/token indexes separately named',
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'data/raw/messages.txt', ROOT / 'data/raw/east.webp',
            ROOT / 'data/raw/west.webp', Path(__file__), HERE / 'prepare.py', HERE / 'PROTOCOL.md', receipt_path,
            ROOT / 'experiments/image_transcription/check.py')},
        'cached_source_hashes': {name: item['sha256'] for name, item in receipt['sources'].items() if name not in failures},
        'network_failures_retained': failures,
        'image_comparisons': {side: image_comparison(ROOT / 'data/raw' / (side + '.webp'), directory / ('wiki_' + side + '.png'))
                              for side in ('east', 'west')},
        'published_gist': {'id': metadata['id'], 'owner': metadata['owner']['login'],
            'created_at': metadata['created_at'], 'updated_at': metadata['updated_at'],
            'description': metadata.get('description'), 'versions': [item['version'] for item in metadata['history']],
            'file': gist_file['filename'], 'git_blob_sha1': BLOB, 'original_and_mirror_bytes_equal': True,
            'independent_source_count_for_two_copies': 1, 'source_code_executed': False},
        'published_storage_table': {'total_64bit_words': total_words, 'total_tokens': total_tokens,
            'total_glyphs': sum(sum(map(len, panel)) for panel in rows.values()),
            'total_row_delimiters': sum(len(panel) for panel in rows.values()),
            'payload_length_histogram': dict(sorted(all_lengths.items())), 'messages': messages,
            'raw_rows_equal': True, 'full_numeric_symbols_matched': 1036,
            'all_canonical_zero_padding_words_reencoded_exactly': True},
        'controls': controls(total_tokens),
        'limitations': ['No authenticated Noita executable hash or original engine extraction trace was supplied.',
            'Public artifact metadata is a hosted-source claim, not game-build authentication.',
            'Original gist and identical mirror are the SAME source, not independent corroborations.',
            'Identical image rasters are shared artifact content, not independent game observations.',
            'Two historical wiki page URLs failed with HTTP403; failures are retained, not silently replaced.',
            'Base-7 storage decoding does not recover encryption, plaintext, language or author intent.',
            'The sole cryptanalytic corpus remains data/corpus.json, unchanged.'],
        'status': 'PUBLIC_ARTIFACT_AND_STORAGE_MATCH; BUILD_AUTHENTICATION_UNRESOLVED'}
    output = ROOT / 'results/input_provenance.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Published words:', total_words, 'tokens:', total_tokens, 'glyphs:', report['published_storage_table']['total_glyphs'])
    print('Payload lengths:', dict(all_lengths))
    print('Both base-7 decoders and exact canonical-word re-encoding agree with all 1036 corpus values.')
    print('Public image equality:', {side: {label: value['equal'] for label, value in item['representations'].items()}
                                     for side, item in report['image_comparisons'].items()})
    print('Declared network failures:', list(failures))
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output))


if __name__ == '__main__':
    main()
