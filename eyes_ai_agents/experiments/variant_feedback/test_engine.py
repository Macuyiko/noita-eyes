"""Pre-fit inverse/tableau/source/plant/control checks; no target map fitting."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.variant_feedback import run as driver
from experiments.variant_feedback.check import (ScalarModel, tableau, decode, encode, regenerate,
                                                control_info, NAMES, LENGTHS)


def main():
    table = tableau(26)
    plaintext, key = 'HELLOWORLD', 'ECSECSECSE'
    encrypted = ''.join(chr(65 + table[ord(k) - 65].index(ord(p) - 65)) for p, k in zip(plaintext, key))
    assert encrypted == 'DCTHMEKPTZ'
    assert ''.join(chr(65 + table[ord(k) - 65][ord(c) - 65]) for c, k in zip(encrypted, key)) == plaintext
    assert (1 - 0) % 83 == (2 - 1) % 83 and (1 + 0) % 83 != (2 + 1) % 83
    print('PASS:published UC Davis example and sum-not-difference partition counterexample', flush=True)
    rng = random.Random(driver.SEED)
    for _ in range(100):
        raw = {name: [rng.randrange(83) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
        coded = driver.decode(raw)
        assert decode(raw) == coded and driver.encode(coded) == raw == encode(coded)
        prefixes = {name: row[:len(row) * 2 // 3] for name, row in raw.items()}
        prefix_codes = driver.decode(prefixes)
        assert all(prefix_codes[name] == coded[name][:len(prefixes[name])] for name in NAMES)
    print('PASS:100full1036cell arithmetic/tableau/inverse/reset/prefix checks', flush=True)
    corpus = driver.old.load_corpus()
    for index in range(16):
        raw, permutation = driver.control(corpus, index)
        info = control_info(corpus, raw, permutation)
        assert info == driver.control_info(corpus, raw, permutation)
        assert info['changed_code_cells'] > 0 and not info['global_code_renaming_equivalent']
    print('PASS:16all-copy/equality preserving nondegenerate numeric-structure controls', flush=True)
    lengths = dict(zip(NAMES, LENGTHS))
    for mi, mode in enumerate(driver.MODES):
        model, scalar = driver.old.build_model(mode), ScalarModel(mode)
        assert model['normalized_sha256'] == scalar.normalized_sha256
        for index in range(2):
            driver.passage(model, lengths, index)
            first = driver.plant(model, lengths, index, driver.SEED + 10000 * mi + 100 + index)
            second = regenerate(scalar, index, driver.SEED + 10000 * mi + 100 + index)
            assert first == second
            print(mode, 'plant', index, first['status'], 'observed codes', first.get('observed_code_labels'), flush=True)
    print('PASS:all source-length and independent carrier/status checks;no target character-map fits')


if __name__ == '__main__':
    main()
