"""POST-evaluation oracle diagnostic; no fitting, no target input/evaluation."""
import itertools
import json
from pathlib import Path

from check import SEED, ROOT, centers, cost, digest, normalize, phase_table, plant, prefix, sha, suffix


def main():
    source = ROOT / 'results/circular_seriation.json'
    report = json.loads(source.read_text())
    assert not report['target_admitted'] and len(report['full_plants']) == 8
    output = ROOT / 'results/circular_seriation_diagnostic.json'
    assert not output.exists(), 'Preserve original post-evaluation diagnostic'
    records = []
    for i, entry in enumerate(report['full_plants']):
        q, keys, _, raw = plant(i)
        assert entry['raw_sha256'] == digest(raw)
        cq = normalize(q)
        ck = [(k + q[0]) % 83 for k in keys]
        if (q[1] - q[0]) % 83 > 41:
            ck = [(29 - k) % 83 for k in ck]
        training = prefix(raw)
        width = max(map(len, training.values()))
        assert all(ck[j] in phases for j, phases in enumerate(phase_table(training, cq, 30)))
        oracle_center = suffix(raw, cq, centers(training, cq, 30))
        oracle_source = suffix(raw, cq, ck[:width])
        assert oracle_source['supported'] == 131 and oracle_source['dense_supported'] == 34
        compatible = []
        # Exact local non-identification witnesses at the TRUE planted q. No optimizer,
        # no extra fitted key, no gate/seed or target change. Report every tested swap.
        wheel = sorted(range(83), key=cq.__getitem__)
        for position in range(83):
            a, b = wheel[position], wheel[(position + 1) % 83]
            candidate = cq.copy()
            candidate[a], candidate[b] = candidate[b], candidate[a]
            if cost(training, candidate, 30) == 0:
                assert all(phase_table(training, candidate, 30))
                compatible.append({'labels': [a, b], 'q_sha256': digest(candidate)})
        records.append({'index': i, 'raw_sha256': digest(raw),
                        'oracle_source_phase': {'supported': 131, 'dense_supported': 34},
                        'oracle_q_frozen_center': {'supported': oracle_center['supported'],
                                                   'dense_supported': oracle_center['dense_supported']},
                        'original_fit': {'supported': entry['fit']['suffix']['supported'],
                                         'dense_supported': entry['fit']['suffix']['dense_supported']},
                        'compatible_true_q_adjacent_swaps': compatible,
                        'tested_adjacent_swaps': 83})
    result = {'schema': 'eyes-circular-seriation-post-diagnostic-v1', 'seed': SEED,
              'report_sha256': sha(source), 'checker_sha256': sha(Path(__file__).with_name('check.py')),
              'diagnostic_sha256': sha(Path(__file__)), 'records': records,
              'boundary': 'Post-evaluation synthetic oracle diagnostic only. No refit,target,control,retuning,gate repair or exclusion.'}
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    for record in records:
        print(record['index'], 'oracle-q center dense', record['oracle_q_frozen_center']['dense_supported'],
              'fitted dense', record['original_fit']['dense_supported'],
              'compatible adjacent swaps', len(record['compatible_true_q_adjacent_swaps']))
    print('Diagnostic SHA256:', sha(output))


if __name__ == '__main__':
    main()
