"""Published vector, position-array mechanics, gauge and full carrier preflight."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.coupled_alphabets import run as driver
from experiments.coupled_alphabets.check import (ScalarModel, position_codec, decode, regenerate,
                                               control_info, NAMES, LENGTHS)


def main():
    left = [ord(c) - 65 for c in 'HXUCZVAMDSLKPEFJRIGTWOBNYQ']
    right = [ord(c) - 65 for c in 'PTLNBQDEOYSFAVZKGJRIHWXUMC']
    plain = [ord(c) - 65 for c in 'WELLDONEISBETTERTHANWELLSAID']
    expected = [ord(c) - 65 for c in 'OAHQHCNYNXTSZJRRHJBYHQKSOUJY']
    assert driver.row_codec(plain, True, left, right) == expected == position_codec(plain, True, left, right)
    assert driver.row_codec(expected, False, left, right) == plain == position_codec(expected, False, left, right)
    print('PASS:Rubin published26letter vector, forward/inverse and independent positions', flush=True)
    rng = random.Random(driver.SEED)
    for _ in range(100):
        raw = {n: [rng.randrange(83) for _ in range(length)] for n, length in zip(NAMES, LENGTHS)}
        codes = driver.decode(raw)
        assert decode(raw) == codes and driver.encode(codes) == raw
        assert all(position_codec(codes[n], encode=True) == raw[n] for n in NAMES)
        prefixes = {n: row[:len(row) * 2 // 3] for n, row in raw.items()}
        decoded_prefix = driver.decode(prefixes)
        assert all(decoded_prefix[n] == codes[n][:len(prefixes[n])] for n in NAMES)
        tau = rng.sample(range(83), 83)
        mapping = [rng.randrange(30) for _ in range(83)]
        adjusted = [mapping[tau.index(c)] for c in range(83)]
        for n in NAMES:
            changed = driver.row_codec(raw[n], right=tau)
            assert changed == [tau[c] for c in codes[n]] == position_codec(raw[n], right=tau)
            assert [adjusted[c] for c in changed] == [mapping[c] for c in codes[n]]
    print('PASS:100full1036cell codec/inverse/reset/prefix/right-label-gauge checks', flush=True)
    corpus = driver.old.load_corpus()
    for i in range(16):
        raw, permutation = driver.control(corpus, i)
        info = control_info(corpus, raw, permutation)
        assert info == driver.control_info(corpus, raw, permutation)
        assert info['changed_code_cells'] > 0 and not info['global_code_renaming_equivalent']
    print('PASS:16full-copy-preserving numeric-order controls, all nondegenerate', flush=True)
    lengths = dict(zip(NAMES, LENGTHS))
    for mi, mode in enumerate(driver.MODES):
        model, scalar = driver.old.build_model(mode), ScalarModel(mode)
        assert model['normalized_sha256'] == scalar.normalized_sha256
        for i in range(2):
            driver.passage(model, lengths, i)
            seed = driver.SEED + 10000 * mi + 100 + i
            first, second = driver.plant(model, lengths, i, seed), regenerate(scalar, i, seed)
            assert first == second
            print(mode, 'plant', i, first['status'], 'observed codes', first.get('observed_code_labels'), flush=True)
    print('PASS:all8source/carrier replay checks;no target map fitting')


if __name__ == '__main__':
    main()
