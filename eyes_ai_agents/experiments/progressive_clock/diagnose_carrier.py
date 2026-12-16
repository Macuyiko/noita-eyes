"""Post-calibration, zero-fit explanation of en_space plant0 carrier failure.

No offsets, keys, pools, seeds or fitted results are modified. This is not a
test of the Noita ciphertext or an exclusion of the progressive cipher family.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.progressive_clock.check import ScalarModel, plain_passage, regenerate, digest, file_hash, NAMES


def main():
    model = ScalarModel('en_space')
    seed = 2026102820
    assert regenerate(model, 0, seed) == {'status': 'UNKNOWN_CARRIER', 'carrier_attempts': 100, 'singleton_failures': 100}
    plain = plain_passage(model, 0)
    counts = Counter(x for row in plain.values() for x in row)
    groups = [int(counts[i] > 0) for i in range(len(model.alphabet))]
    for row in plain.values():
        for a, b in zip(row, row[1:]):
            if a == b:
                groups[a] = 2
    while sum(groups) < 83:
        selected = max((i for i in range(len(groups)) if groups[i] < counts[i]),
                       key=lambda i: (counts[i] / (groups[i] + 1), -i))
        groups[selected] += 1
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    pools, mapping, at = [], [-1] * 83, 0
    for letter, count in enumerate(groups):
        pool = labels[at:at + count]
        pools.append(pool)
        for label in pool:
            mapping[label] = letter
        at += count
    failures, forced_adjacent_singletons = [], []
    for name in NAMES:
        row = plain[name]
        wheel = list(range(83))
        reachable = None
        for position, letter in enumerate(row):
            emitted = {wheel[code] for code in pools[letter]}
            next_reachable = emitted if reachable is None else {
                value for value in emitted if any(value != previous for previous in reachable)}
            if not next_reachable:
                failures.append({'panel': name, 'position': position,
                                 'previous_reachable_raw_values': sorted(reachable),
                                 'current_possible_raw_values': sorted(emitted),
                                 'letter': model.alphabet[letter]})
                break
            reachable = next_reachable
            wheel = wheel[1:] + wheel[:1]
        for position in range(1, len(row)):
            first, second = pools[row[position - 1]], pools[row[position]]
            if len(first) == len(second) == 1 and (first[0] - second[0]) % 83 == 1:
                forced_adjacent_singletons.append({'panel': name, 'positions': [position - 1, position],
                                                  'plaintext_pair': ''.join(model.alphabet[x] for x in row[position - 1:position + 1]),
                                                  'codes': [first[0], second[0]]})
    assert failures
    for record in failures:
        assert record['previous_reachable_raw_values'] == record['current_possible_raw_values']
        assert len(record['current_possible_raw_values']) == 1
    report = {'schema': 'eyes-progressive-frozen-carrier-no-refit-diagnostic-v1',
              'status': 'post-evaluation explanatory diagnostic;zero fits', 'mode': 'en_space', 'plant_index': 0,
              'seed': seed, 'reserved_offset': 24000, 'planted_key_sha256': digest(mapping),
              'plaintext_sha256': digest(plain), 'exhausted_draws': 100,
              'no_double_path_obstructions': failures, 'adjacent_singleton_obstructions': forced_adjacent_singletons,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in
                         (Path(__file__), HERE / 'check.py', ROOT / 'experiments/homophonic_language/resources/en.txt')},
              'scope': 'Only this frozen synthetic plaintext/pool assignment lacks a no-double carrier; no Noita/cipher/language exclusion.'}
    output = ROOT / 'results/progressive_clock_carrier_diagnostic.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
    print('Diagnostic SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
