"""Pre-fit exhaustive/inverse/reset/partition/carrier checks, no map fitting."""
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.previous_omission import run as driver
from experiments.previous_omission.check import (ScalarModel, list_decode, list_encode, decode, encode,
                                               regenerate, control_info, NAMES, LENGTHS)
from experiments.stream_codecs.run import transform


def identical_partition(left, right):
    return all((a == b) == (c == d) for (a, c), (b, d) in itertools.product(zip(left, right), repeat=2))


def main():
    count = 0
    for length in (1, 2, 3):
        for row in itertools.product(range(5), repeat=length):
            if any(a == b for a, b in zip(row, row[1:])):
                continue
            codes = [row[0]] + [b - int(b > a) for a, b in zip(row, row[1:])]
            assert list_decode(row, 5) == codes and list_encode(codes, 5) == list(row)
            count += 1
    print('PASS:', count, 'tiny exhaustive no-double sequences and inverse checks', flush=True)
    rng = random.Random(driver.SEED)
    for _ in range(100):
        raw = {}
        for name, length in zip(NAMES, LENGTHS):
            row = [rng.randrange(83)]
            for _ in range(length - 1):
                row.append(rng.choice([x for x in range(83) if x != row[-1]]))
            raw[name] = row
        codes = driver.decode(raw)
        assert decode(raw) == codes and driver.encode(codes) == raw == encode(codes)
        prefixes = {name: row[:len(row) * 2 // 3] for name, row in raw.items()}
        prefix_codes = driver.decode(prefixes)
        assert all(prefix_codes[name] == codes[name][:len(prefixes[name])] for name in NAMES)
        assert all(x < 82 for row in codes.values() for x in row[1:])
    for value in range(83):
        try:
            driver.decode({name: [value, value] for name in NAMES})
        except AssertionError:
            pass
        else:
            raise AssertionError('arithmetic codec accepted double')
        try:
            list_decode([value, value])
        except ValueError:
            pass
        else:
            raise AssertionError('independent codec accepted double')
    print('PASS:100full1036cell arithmetic/list-deletion/inverse/reset/prefix checks;83double negatives', flush=True)
    pairs = [(a, b) for a in range(5) for b in range(5) if a != b]
    omission = [list_decode([a, b], 5)[1] for a, b in pairs]
    for other in ([b for a, b in pairs], [(b - a) % 5 for a, b in pairs], [(b + a) % 5 for a, b in pairs]):
        assert not identical_partition(omission, other)
    first = {name: [0, 1, 2] for name in NAMES}
    second = {name: [3, 1, 2] for name in NAMES}
    assert driver.decode(first)['E1'][-1] == driver.decode(second)['E1'][-1]
    for codec in ('move_front', 'move_back'):
        assert transform(first, codec)['E1'][-1] != transform(second, codec)['E1'][-1]
    print('PASS:omission partition differs from raw/difference/sum and persistent N07decks', flush=True)
    corpus = driver.old.load_corpus()
    for index in range(16):
        raw, permutation = driver.control(corpus, index)
        info = control_info(corpus, raw, permutation)
        assert info == driver.control_info(corpus, raw, permutation)
        assert info['changed_code_cells'] > 0 and not info['global_code_renaming_equivalent']
    print('PASS:16global-copy-preserving nondegenerate raw controls', flush=True)
    lengths = dict(zip(NAMES, LENGTHS))
    for mi, mode in enumerate(driver.MODES):
        model, scalar = driver.old.build_model(mode), ScalarModel(mode)
        assert model['normalized_sha256'] == scalar.normalized_sha256
        for index in range(2):
            driver.passage(model, lengths, index)
            seed = driver.SEED + 10000 * mi + 100 + index
            first = driver.plant(model, lengths, index, seed)
            second = regenerate(scalar, index, seed)
            assert first == second
            print(mode, 'plant', index, first['status'], 'observed codes', first.get('observed_code_labels'), flush=True)
    print('PASS:all8full-length resource/carrier checks;no target map fitting')


if __name__ == '__main__':
    main()
