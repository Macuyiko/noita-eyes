"""Independent bit-row shape scan; no connected-components or core imports."""
import hashlib
import json
import random
import re
from collections import defaultdict
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
SEED = 2026102709


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def scan(image, calibration):
    width, height = image.size
    glyph_w, glyph_h = calibration['shape']
    raw = image.convert('L').tobytes()
    binary_rows = [sum((1 << x) for x in range(width) if raw[y * width + x] < 128) for y in range(height)]
    templates = {bytes.fromhex(item['binary']): str(item['digit']) for item in calibration['templates']}
    masks = list(templates)
    dark = [(i % glyph_w, i // glyph_w) for i in range(glyph_w * glyph_h) if all(mask[i] for mask in masks)]
    white = [(i % glyph_w, i // glyph_w) for i in range(glyph_w * glyph_h) if not any(mask[i] for mask in masks)]
    recognized, unknown = {}, []
    for top in range(height - glyph_h + 1):
        possible = (1 << (width - glyph_w + 1)) - 1
        for x, y in dark:
            possible &= binary_rows[top + y] >> x
            if not possible:
                break
        if not possible:
            continue
        for x, y in white:
            possible &= ~(binary_rows[top + y] >> x)
            if not possible:
                break
        while possible:
            bit = possible & -possible
            left = bit.bit_length() - 1
            possible -= bit
            value = bytes(int(raw[(top + y) * width + left + x] < 128)
                          for y in range(glyph_h) for x in range(glyph_w))
            box = (left, top, left + glyph_w, top + glyph_h)
            if value in templates:
                recognized[box] = templates[value]
            else:
                unknown.append(box)
    return recognized, unknown


def grouped(recognized, side, calibration):
    row_boxes = defaultdict(list)
    for box, value in recognized.items():
        row_boxes[box[1]].append((box, value))
    groups, current, previous_y = [], [], None
    dy = calibration['grids'][side]['dy']
    for y, row in sorted(row_boxes.items()):
        if previous_y is not None and y - previous_y > 2 * dy:
            groups.append(current)
            current = []
        current.append(sorted(row))
        previous_y = y
    if current:
        groups.append(current)
    assert len(groups) == (5 if side == 'east' else 4)
    rows, boxes = {}, {}
    for number, panel in enumerate(groups, 1):
        name = side[0].upper() + str(number)
        rows[name] = [''.join(value for _, value in row) for row in panel]
        boxes[name] = [[list(box) for box, _ in row] for row in panel]
    return rows, boxes


def redraw(image, boxes, rows, calibration):
    result = image.copy()
    glyph_w, glyph_h = calibration['shape']
    masks = {str(item['digit']): bytes.fromhex(item['binary']) for item in calibration['templates']}
    for name, panel in boxes.items():
        for row, row_boxes in enumerate(panel):
            for column, box in enumerate(row_boxes):
                mask = masks[rows[name][row][column]]
                tile = Image.new('RGB', (glyph_w, glyph_h), 'white')
                for index, bit in enumerate(mask):
                    if bit:
                        tile.putpixel((index % glyph_w, index // glyph_w), (0, 0, 0))
                result.paste(tile, (box[0], box[1]))
    return result


def raw_reference():
    rows, current = {}, None
    count = 0
    for line in (ROOT / 'data/raw/messages.txt').read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'Message (\d+) \((East|West) (\d+)\)', line)
        if match:
            number, side, index = match.groups()
            assert int(number) == count
            count += 1
            current = side[0] + index
            rows[current] = []
        elif not line.strip():
            current = None
        elif current is not None:
            assert re.fullmatch(r'[0-4]+5', line)
            rows[current].append(line[:-1])
    assert set(rows) == set(NAMES)
    return rows


def numeric(rows):
    result, coordinates = {}, {}
    for name in NAMES:
        values, points = [], []
        for row in range(0, len(rows[name]), 2):
            top, bottom = rows[name][row:row + 2]
            total = len(top) + len(bottom)
            assert total % 3 == 0
            count = total // 3
            assert len(top) == 3 * (count // 2) + 2 * (count % 2)
            assert len(bottom) == 3 * (count // 2) + count % 2
            for block in range(count // 2):
                offset = 3 * block
                triples = [((row, offset), (row, offset + 1), (row + 1, offset)),
                           ((row + 1, offset + 2), (row + 1, offset + 1), (row, offset + 2))]
                for triple in triples:
                    digits = [int(rows[name][r][c]) for r, c in triple]
                    values.append(25 * digits[0] + 5 * digits[1] + digits[2])
                    points.append([list(point) for point in triple])
            if count % 2:
                offset = 3 * (count // 2)
                triple = [(row, offset), (row, offset + 1), (row + 1, offset)]
                digits = [int(rows[name][r][c]) for r, c in triple]
                values.append(25 * digits[0] + 5 * digits[1] + digits[2])
                points.append([list(point) for point in triple])
        result[name], coordinates[name] = values, points
    return result, coordinates


def main():
    path = ROOT / 'results/image_transcription.json'
    report = json.loads(path.read_text())
    assert report['status'] == 'LOCAL_MATCH'
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    calibration = json.loads((ROOT / 'results/image_transcription_calibration.json').read_text())
    assert digest(calibration) == report['frozen_calibration_sha256']
    assert calibration == report['calibration']
    w, h = calibration['shape']
    masks = [bytes.fromhex(item['binary']) for item in calibration['templates']]
    common = bytes(int(all(mask[i] for mask in masks)) for i in range(w * h))
    assert common.hex() == calibration['common_outline']
    for item, mask in zip(calibration['templates'], masks):
        assert hashlib.sha256(mask).hexdigest() == item['sha256']
        residual = [(i % w - (w - 1) / 2, i // w - (h - 1) / 2)
                    for i, bit in enumerate(mask) if bit and not common[i]]
        centroid = [sum(p[0] for p in residual) / len(residual), sum(p[1] for p in residual) / len(residual)]
        assert centroid == item['residual_centroid']
        x, y = centroid
        if x == 0 and y == 0:
            label = 0
        elif abs(x) > abs(y):
            label = 2 if x > 0 else 4
        elif abs(y) > abs(x):
            label = 3 if y > 0 else 1
        else:
            raise AssertionError('ambiguous geometric pupil direction')
        assert label == item['digit']
    images = {side: Image.open(ROOT / 'data/raw' / (side + '.webp')) for side in ('east', 'west')}
    rows, boxes, metadata = {}, {}, {}
    for side, image in images.items():
        recognized, unknown = scan(image, calibration)
        assert not unknown, (side, unknown[:10])
        side_rows, side_boxes = grouped(recognized, side, calibration)
        assert side_boxes == report['glyph_boxes'][side]
        rows.update(side_rows)
        boxes[side] = side_boxes
        metadata[side] = {'size': list(image.size), 'mode': image.mode, 'format': image.format,
                          'info': {key: str(value) for key, value in image.info.items()}}
    assert rows == report['extracted_rows'] == raw_reference()
    assert sum(len(row) for panel in rows.values() for row in panel) == report['glyph_count'] == 3108
    values, points = numeric(rows)
    canonical = json.loads((ROOT / 'data/corpus.json').read_text())
    assert canonical['schema'] == 'eyes-full-ciphertext-v1'
    assert values == report['derived_values'] == canonical['full']
    assert points == report['symbol_glyph_coordinates']
    assert sum(map(len, values.values())) == 1036
    rng = random.Random(SEED)
    recovered = 0
    for side in ('east', 'west'):
        side_names = [side[0].upper() + str(i) for i in range(1, 6 if side == 'east' else 5)]
        for index in range(8):
            wanted = {name: [''.join(str(rng.randrange(5)) for _ in row) for row in rows[name]] for name in side_names}
            synthetic = redraw(Image.new('RGB', images[side].size, 'white'), boxes[side], wanted, calibration)
            recognized, unknown = scan(synthetic, calibration)
            assert not unknown
            found, _ = grouped(recognized, side, calibration)
            expected = report['controls']['synthetic_recovery'][recovered]
            assert found == wanted
            assert digest(found) == expected['expected_sha256'] == expected['extracted_sha256']
            recovered += 1
        wanted = {name: [row.translate(str.maketrans('01234', '02341')) for row in rows[name]] for name in side_names}
        rotated = redraw(images[side], boxes[side], wanted, calibration)
        recognized, unknown = scan(rotated, calibration)
        assert not unknown and grouped(recognized, side, calibration)[0] == wanted
        new = bytes(int(any(mask[i] for mask in masks)) for i in range(w * h))
        damaged = images[side].copy()
        first_box = boxes[side][side_names[0]][0][0]
        tile = Image.frombytes('L', (w, h), bytes(0 if bit else 255 for bit in new)).convert('RGB')
        damaged.paste(tile, (first_box[0], first_box[1]))
        _, unknown = scan(damaged, calibration)
        assert tuple(first_box) in unknown
    audit = {'schema': 'eyes-independent-bit-row-image-audit-v1',
        'result_sha256': file_hash(path), 'checker_sha256': file_hash(Path(__file__)),
        'gallery_sha256': file_hash(ROOT / report['template_gallery']),
        'image_metadata': metadata, 'glyphs_independently_matched': 3108,
        'full_numeric_symbols_matched': 1036, 'synthetic_images_recovered': recovered,
        'rotated_pupil_controls_verified': 2, 'unknown_pattern_controls_verified': 2,
        'scope': 'Local pixel/transcription agreement only; game provenance and upstream independence NOT established.'}
    output = ROOT / 'results/image_transcription_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: independent full-image bit-row scan; 3108 glyphs and 1036 full symbols match')
    print('PASS: 16 synthetic images, two pupil rotations and two UNKNOWN controls independently verified')
    print('Audit:', output.relative_to(ROOT), 'sha256=' + file_hash(output))


if __name__ == '__main__':
    main()
