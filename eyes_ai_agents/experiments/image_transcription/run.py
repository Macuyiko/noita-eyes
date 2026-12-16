"""Pixel-only local image transcription; no numeric labels train recognition."""
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import PIL
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 2026102709
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


class Unknown(ValueError):
    pass


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def raster(image):
    return bytearray(int(value < 128) for value in image.convert('L').tobytes())


def components(mask, width, height):
    seen = bytearray(len(mask))
    boxes = []
    for seed, dark in enumerate(mask):
        if not dark or seen[seed]:
            continue
        seen[seed] = 1
        stack = [seed]
        left = right = seed % width
        top = bottom = seed // width
        while stack:
            point = stack.pop()
            x, y = point % width, point // width
            left, right, top, bottom = min(left, x), max(right, x), min(top, y), max(bottom, y)
            for yy in range(max(0, y - 1), min(height, y + 2)):
                for xx in range(max(0, x - 1), min(width, x + 2)):
                    neighbor = yy * width + xx
                    if mask[neighbor] and not seen[neighbor]:
                        seen[neighbor] = 1
                        stack.append(neighbor)
        boxes.append((left, top, right + 1, bottom + 1))
    return boxes


def mode(counter, label):
    if not counter:
        raise Unknown('no candidates for ' + label)
    winners = [value for value, count in counter.items() if count == max(counter.values())]
    if len(winners) != 1:
        raise Unknown('ambiguous mode for ' + label)
    return winners[0]


def patch(mask, image_width, box):
    left, top, right, bottom = box
    return bytes(mask[y * image_width + x] for y in range(top, bottom) for x in range(left, right))


def detect(image):
    width, height = image.size
    mask = raster(image)
    all_boxes = components(mask, width, height)
    candidates = Counter()
    for left, top, right, bottom in all_boxes:
        w, h = right - left, bottom - top
        if 7 <= w <= 16 and 3 <= h <= 9 and 2 * w >= 3 * h:
            candidates[(w, h)] += 1
    shape = mode(candidates, 'glyph dimensions')
    boxes = sorted([box for box in all_boxes if (box[2] - box[0], box[3] - box[1]) == shape],
                   key=lambda box: (box[1], box[0]))
    return {'size': [width, height], 'shape': list(shape), 'mask': mask, 'boxes': boxes,
            'patches': [patch(mask, width, box) for box in boxes],
            'candidate_shapes': [[w, h, n] for (w, h), n in sorted(candidates.items())],
            'component_count': len(all_boxes)}


def geometry(detected, side):
    row_boxes = defaultdict(list)
    for box in detected['boxes']:
        row_boxes[box[1]].append(box)
    ys = sorted(row_boxes)
    horizontal = Counter(b[0] - a[0] for row in row_boxes.values()
                         for a, b in zip(sorted(row), sorted(row)[1:]))
    vertical = Counter(b - a for a, b in zip(ys, ys[1:]))
    dx, dy = mode(horizontal, 'horizontal pitch'), mode(vertical, 'vertical pitch')
    panels, current = [], []
    for y in ys:
        if current and y - current[-1][0][1] > 2 * dy:
            panels.append(current)
            current = []
        current.append(sorted(row_boxes[y]))
    if current:
        panels.append(current)
    expected_panels = 5 if side == 'east' else 4
    if len(panels) != expected_panels:
        raise Unknown(f'{side}: found {len(panels)} panels instead of captioned {expected_panels}')
    origin = panels[0][0][0][0]
    for panel in panels:
        if len(panel) % 2:
            raise Unknown('unpaired glyph rows')
        for row_index, row in enumerate(panel):
            if row[0][0] != origin + (dx // 2 if row_index % 2 else 0):
                raise Unknown('row origin/alternating offset mismatch')
            if any(b[0] - a[0] != dx for a, b in zip(row, row[1:])):
                raise Unknown('nonuniform within-row pitch')
            if row_index and row[0][1] - panel[row_index - 1][0][1] != dy:
                raise Unknown('nonuniform within-panel vertical pitch')
    return {'dx': dx, 'dy': dy, 'origin_left': origin, 'panels': panels}


def template_map(detected):
    shapes = {tuple(data['shape']) for data in detected.values()}
    if len(shapes) != 1:
        raise Unknown('images disagree on modal glyph dimensions')
    w, h = next(iter(shapes))
    templates = sorted({value for data in detected.values() for value in data['patches']})
    if len(templates) != 5:
        raise Unknown(f'found {len(templates)} exact binary templates instead of 5')
    common = bytes(int(all(value[i] for value in templates)) for i in range(w * h))
    items = []
    for value in templates:
        residual = [(i % w, i // w) for i, bit in enumerate(value) if bit and not common[i]]
        if not residual:
            raise Unknown('empty residual pupil in one template')
        x = sum(p[0] for p in residual) / len(residual) - (w - 1) / 2
        y = sum(p[1] for p in residual) / len(residual) - (h - 1) / 2
        items.append({'binary': value.hex(), 'residual_centroid': [x, y], 'radius_squared': x * x + y * y})
    neutral_radius = min(item['radius_squared'] for item in items)
    if sum(item['radius_squared'] == neutral_radius for item in items) != 1:
        raise Unknown('neutral pupil centroid is not unique')
    for item in items:
        x, y = item['residual_centroid']
        if item['radius_squared'] == neutral_radius:
            label = 0
        elif abs(x) == abs(y):
            raise Unknown('directional centroid tie')
        elif abs(x) > abs(y):
            label = 2 if x > 0 else 4
        else:
            label = 3 if y > 0 else 1
        item['digit'] = label
        item['sha256'] = hashlib.sha256(bytes.fromhex(item['binary'])).hexdigest()
    if sorted(item['digit'] for item in items) != list(range(5)):
        raise Unknown('pupil geometry does not give exactly one of each direction')
    return {'shape': [w, h], 'common_outline': common.hex(), 'templates': sorted(items, key=lambda x: x['digit'])}


def transcribe(image, side, calibration):
    detected = detect(image)
    if detected['shape'] != calibration['shape']:
        raise Unknown('modal geometry changed from frozen calibration')
    grid = geometry(detected, side)
    expected = calibration['grids'][side]
    if any(grid[key] != expected[key] for key in ('dx', 'dy', 'origin_left')):
        raise Unknown('grid geometry changed from frozen calibration')
    lookup = {bytes.fromhex(item['binary']): str(item['digit']) for item in calibration['templates']}
    rows, boxes = {}, {}
    for number, panel in enumerate(grid['panels'], 1):
        name = side[0].upper() + str(number)
        rows[name], boxes[name] = [], []
        for row in panel:
            values = []
            for box in row:
                value = patch(detected['mask'], image.width, box)
                if value not in lookup:
                    raise Unknown(f'unrecognized pupil template at image box {box}')
                values.append(lookup[value])
            rows[name].append(''.join(values))
            boxes[name].append([list(box) for box in row])
    return rows, boxes


def reference_rows():
    text = (ROOT / 'data/raw/messages.txt').read_text(encoding='utf-8')
    pattern = re.compile(r'Message (\d+) \((East|West) (\d+)\)\n((?:[0-4]+5\n)+)')
    result = {}
    for index, (number, side, panel, block) in enumerate(pattern.findall(text)):
        if int(number) != index:
            raise ValueError('reference block numbering mismatch')
        result[side[0] + panel] = [row[:-1] for row in block.splitlines()]
    if set(result) != set(NAMES):
        raise ValueError('not exactly nine raw reference blocks')
    return result


def trigrams(rows):
    corpus, coordinates = {}, {}
    for name in NAMES:
        output, positions = [], []
        if len(rows[name]) % 2:
            raise ValueError('unpaired extracted rows')
        for row in range(0, len(rows[name]), 2):
            upper, lower = rows[name][row:row + 2]
            a = b = 0
            upright = True
            while a < len(upper) or b < len(lower):
                if upright:
                    if a + 2 > len(upper) or b + 1 > len(lower):
                        raise ValueError('incomplete extracted upright triangle')
                    points = [[row, a], [row, a + 1], [row + 1, b]]
                    digits = upper[a:a + 2] + lower[b]
                    a, b = a + 2, b + 1
                else:
                    if a + 1 > len(upper) or b + 2 > len(lower):
                        raise ValueError('incomplete extracted inverted triangle')
                    points = [[row + 1, b + 1], [row + 1, b], [row, a]]
                    digits = lower[b + 1] + lower[b] + upper[a]
                    a, b = a + 1, b + 2
                output.append(int(digits, 5))
                positions.append(points)
                upright = not upright
        corpus[name], coordinates[name] = output, positions
    return corpus, coordinates


def render(image, boxes, desired_rows, calibration):
    output = image.copy()
    masks = {str(item['digit']): bytes.fromhex(item['binary']) for item in calibration['templates']}
    w, h = calibration['shape']
    tiles = {key: Image.frombytes('L', (w, h), bytes(0 if bit else 255 for bit in value)).convert('RGB')
             for key, value in masks.items()}
    for name, panel in boxes.items():
        for row, row_boxes in enumerate(panel):
            for column, box in enumerate(row_boxes):
                output.paste(tiles[desired_rows[name][row][column]], (box[0], box[1]))
    return output


def controls(images, rows, boxes, calibration):
    recovery, rotations, unknowns = [], [], []
    rng = random.Random(SEED)
    for side in ('east', 'west'):
        for index in range(8):
            wanted = {name: [''.join(str(rng.randrange(5)) for _ in row) for row in values]
                      for name, values in rows.items() if name[0] == side[0].upper()}
            blank = Image.new('RGB', images[side].size, 'white')
            synthetic = render(blank, boxes[side], wanted, calibration)
            found, _ = transcribe(synthetic, side, calibration)
            assert found == wanted
            recovery.append({'side': side, 'index': index, 'expected_sha256': digest(wanted),
                             'extracted_sha256': digest(found), 'glyphs': sum(len(row) for panel in found.values() for row in panel)})
        rotate = str.maketrans('01234', '02341')
        wanted = {name: [row.translate(rotate) for row in values] for name, values in rows.items()
                  if name[0] == side[0].upper()}
        changed = render(images[side], boxes[side], wanted, calibration)
        found, _ = transcribe(changed, side, calibration)
        assert found == wanted and found != {name: values for name, values in rows.items() if name in found}
        rotations.append({'side': side, 'expected_sha256': digest(wanted), 'extracted_sha256': digest(found)})
        values = [bytes.fromhex(item['binary']) for item in calibration['templates']]
        new = bytearray(int(any(value[i] for value in values)) for i in range(len(values[0])))
        if bytes(new) in values:
            raise Unknown('cannot construct a distinct union-pupil negative control')
        box = next(iter(boxes[side].values()))[0][0]
        w, h = calibration['shape']
        damaged = images[side].copy()
        damaged.paste(Image.frombytes('L', (w, h), bytes(0 if bit else 255 for bit in new)).convert('RGB'),
                      (box[0], box[1]))
        try:
            transcribe(damaged, side, calibration)
        except Unknown as error:
            unknowns.append({'side': side, 'box': box, 'status': 'UNKNOWN_CORRECTLY_REPORTED', 'reason': str(error)})
        else:
            raise AssertionError('unknown pupil was forced into a known class')
    return {'synthetic_recovery': recovery, 'pupil_rotations': rotations, 'unknown_patterns': unknowns}


def gallery(images, detected, calibration):
    scale = 16
    w, h = calibration['shape']
    output = Image.new('RGB', (5 * (w * scale + 20), h * scale + 50), 'white')
    draw = ImageDraw.Draw(output)
    labels = ('center', 'up', 'right', 'down', 'left')
    for item in calibration['templates']:
        digit = item['digit']
        target = bytes.fromhex(item['binary'])
        side = next(side for side, data in detected.items() if target in data['patches'])
        index = detected[side]['patches'].index(target)
        box = detected[side]['boxes'][index]
        enlarged = images[side].crop(box).resize((w * scale, h * scale), Image.Resampling.NEAREST)
        x = digit * (w * scale + 20)
        output.paste(enlarged, (x, 25))
        draw.text((x + 3, 4), str(digit) + ' ' + labels[digit], fill='black')
        item['example_source'] = {'side': side, 'box': list(box)}
    path = ROOT / 'results/image_transcription_templates.png'
    output.save(path)
    return str(path.relative_to(ROOT)).replace('\\', '/')


def main():
    images = {side: Image.open(ROOT / 'data/raw' / (side + '.webp')).convert('RGB') for side in ('east', 'west')}
    report = {'schema': 'eyes-local-pixel-transcription-v1', 'seed': SEED, 'pillow_version': PIL.__version__,
        'pixel_coordinates': 'zero-based image (left,top,right,bottom), half-open',
        'corpus_coordinates': 'zero-based, header-inclusive, half-open',
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/raw/east.webp', ROOT / 'data/raw/west.webp', ROOT / 'data/raw/messages.txt',
            ROOT / 'data/corpus.json', Path(__file__), HERE / 'PROTOCOL.md')},
        'limitations': ['Local annotated legacy diagrams; original game-build authenticity/upstream independence not established.',
            'All target images and numeric corpus previously inspected; no blind historical discovery.',
            'Extracted rows are validation evidence only, never a replacement cryptanalytic corpus.',
            'No mechanism, key, plaintext, language or author-intended triangle order is established.']}
    target = ROOT / 'results/image_transcription.json'
    try:
        detected = {side: detect(image) for side, image in images.items()}
        report['image_geometry'] = {side: {key: data[key] for key in ('size', 'shape', 'candidate_shapes', 'component_count')}
                                    for side, data in detected.items()}
        calibration = template_map(detected)
        calibration['grids'] = {}
        for side, data in detected.items():
            grid = geometry(data, side)
            calibration['grids'][side] = {key: grid[key] for key in ('dx', 'dy', 'origin_left')}
        report['template_gallery'] = gallery(images, detected, calibration)
        report['calibration'] = calibration
        report['frozen_calibration_sha256'] = digest(calibration)
        # Pixel geometry/classification is now frozen, before reference parsing.
        (ROOT / 'results/image_transcription_calibration.json').write_text(json.dumps(calibration, indent=2) + '\n')
        rows, source_boxes = {}, {}
        for side, image in images.items():
            extracted, side_boxes = transcribe(image, side, calibration)
            rows.update(extracted)
            source_boxes[side] = side_boxes
        report['extracted_rows'] = rows
        report['glyph_boxes'] = source_boxes
        report['glyph_count'] = sum(len(row) for panel in rows.values() for row in panel)
        report['controls'] = controls(images, rows, source_boxes, calibration)
        reference = reference_rows()
        mismatch = []
        for name in NAMES:
            if len(rows[name]) != len(reference[name]):
                mismatch.append({'panel': name, 'kind': 'row_count'})
            for row_index in range(max(len(rows[name]), len(reference[name]))):
                got = rows[name][row_index] if row_index < len(rows[name]) else ''
                expected = reference[name][row_index] if row_index < len(reference[name]) else ''
                for column in range(max(len(got), len(expected))):
                    a, b = (got[column] if column < len(got) else None), (expected[column] if column < len(expected) else None)
                    if a != b:
                        mismatch.append({'panel': name, 'row': row_index, 'column': column, 'image': a, 'reference': b})
        numeric, coordinates = trigrams(rows)
        canonical = json.loads((ROOT / 'data/corpus.json').read_text())
        assert canonical['schema'] == 'eyes-full-ciphertext-v1'
        report.update(raw_mismatches=mismatch, numeric_matches_corpus=numeric == canonical['full'],
                      derived_values=numeric, symbol_glyph_coordinates=coordinates,
                      status='LOCAL_MATCH' if not mismatch and numeric == canonical['full'] else 'DISCREPANCY')
    except Unknown as error:
        report.update(status='UNKNOWN_PIXEL_MODEL', reason=str(error))
    target.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Status:', report['status'])
    if 'reason' in report:
        print('Reason:', report['reason'])
    else:
        print('Glyphs:', report['glyph_count'], 'raw mismatches:', len(report['raw_mismatches']),
              'full numeric match:', report['numeric_matches_corpus'])
    print('Result:', target.relative_to(ROOT), 'sha256=' + file_hash(target))


if __name__ == '__main__':
    main()
