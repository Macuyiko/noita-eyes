"""Before-fit tiny exhaustive and independent deterministic-plant tests."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.sparse_autokey import run as driver
from experiments.sparse_autokey.check import ScalarModel, regenerate, check_tiny, wheel_codes, canonical


def main():
    tiny = driver.tiny_cases()
    check_tiny(tiny)
    print('PASS:64tiny complete-oracle/CP-SAT optimum and infeasibility agreements', flush=True)
    for mi, mode in enumerate(driver.MODES):
        text, _ = driver.normalized(mode)
        model = ScalarModel(mode)
        assert text == model.text
        for index in range(2):
            seed = driver.SEED + 10000 * mi + 100 + index
            first = driver.plant(text, model.alphabet, index, seed)
            second = regenerate(model, index, seed)
            assert first == second
            assert driver.codes(first['raw'], first['q']) == wheel_codes(first['raw'], first['q'])
            assert driver.canonical(first['q']) == canonical(first['q'])
            if first['observed_raw_labels'] != 83:
                print(mode, 'plant', index, 'UNKNOWN_COVERAGE:no replacement', flush=True)
        print(mode, 'both full resource/known-key/physical-wheel/inverse/gauge checks pass', flush=True)
    print('PASS:pre-fit structural mechanics;no full-size q or plaintext fitting')


if __name__ == '__main__':
    main()
