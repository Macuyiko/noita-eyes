"""Before-fit codec/inverse/preflight/carrier/control checks, no target map fit."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.progressive_clock import run as engine
from experiments.progressive_clock.check import (ScalarModel, wheel_decode, wheel_encode, regenerate,
                                                  conditional_info, NAMES, LENGTHS)


def main():
    rng = random.Random(2026102720)
    for _ in range(100):
        raw = {name: [rng.randrange(83) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
        codes = engine.decode(raw)
        assert codes == wheel_decode(raw)
        assert engine.encode(codes) == raw == wheel_encode(codes)
        # Prefix codes cannot depend on suffix contents; suffix must retain
        # original clock phase rather than reset when the scoring split starts.
        prefixes = {name: row[:len(row) * 2 // 3] for name, row in raw.items()}
        decoded_prefixes = engine.decode(prefixes)
        assert all(decoded_prefixes[name] == codes[name][:len(prefixes[name])] for name in NAMES)
    print('PASS:100full1036symbol random codecs/inverses, explicit wheels, wraps and prefix causality', flush=True)
    corpus = engine.old.load_corpus()
    for index in range(16):
        raw, permutation = engine.control(corpus, index)
        info = conditional_info(corpus, raw, permutation)
        assert info == engine.control_info(corpus, raw, permutation)
        assert info['changed_code_cells'] > 0 and not info['global_code_renaming_equivalent']
    print('PASS:16global raw controls preserve all copies/equalities; none is a code-renaming invariance', flush=True)
    lengths = dict(zip(NAMES, LENGTHS))
    for mode_index, mode in enumerate(engine.MODES):
        model, scalar = engine.old.build_model(mode), ScalarModel(mode)
        assert model['normalized_sha256'] == scalar.normalized_sha256
        for index in range(2):
            seed = engine.SEED + 10000 * mode_index + 100 + index
            engine.passage(model, lengths, index)
            first = engine.plant(model, lengths, index, seed)
            second = regenerate(scalar, index, seed)
            assert first == second
            if first['status'] == 'UNKNOWN_CARRIER':
                assert first['carrier_attempts'] == 100
                print(mode, 'plant', index, 'UNKNOWN_CARRIER;100frozen draws exhausted;no replacement', flush=True)
            else:
                assert first['status'] == 'PLANT_READY', first
                assert sum(map(len, first['raw'].values())) == 1036
                assert first['codes'] == wheel_decode(first['raw'])
        print(mode, 'both frozen source lengths and independent plant/status/carrier replay checked', flush=True)
    print('PASS:all pre-fit progressive checks; no Noita/control character maps fitted')


if __name__ == '__main__':
    main()
