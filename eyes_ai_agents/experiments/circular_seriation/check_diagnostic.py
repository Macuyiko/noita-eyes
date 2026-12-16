"""Audit post-evaluation swap outcomes using phase tables, not arc penalties."""
import json
from pathlib import Path

from check import ROOT, centers, digest, normalize, phase_table, plant, prefix, sha, suffix


def main():
    source = ROOT / 'results/circular_seriation_diagnostic.json'
    diagnostic = json.loads(source.read_text())
    assert diagnostic['report_sha256'] == sha(ROOT / 'results/circular_seriation.json')
    assert diagnostic['diagnostic_sha256'] == sha(Path(__file__).with_name('diagnose.py'))
    assert diagnostic['checker_sha256'] == sha(Path(__file__).with_name('check.py'))
    assert len(diagnostic['records']) == 8
    count = 0
    for i, entry in enumerate(diagnostic['records']):
        q, keys, _, raw = plant(i)
        training = prefix(raw)
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        cq = normalize(q)
        oracle = suffix(raw, cq, centers(training, cq, 30))
        assert entry['oracle_q_frozen_center'] == {'supported': oracle['supported'],
                                                  'dense_supported': oracle['dense_supported']}
        # Verify source-key suffix memberships without gauge arithmetic.
        direct = suffix(raw, q, keys[:max(map(len, training.values()))])
        assert entry['oracle_source_phase'] == {'supported': direct['supported'], 'dense_supported': direct['dense_supported']}
        order = sorted(range(83), key=cq.__getitem__)
        expected = []
        for j in range(83):
            a, b = order[j], order[(j + 1) % 83]
            candidate = cq.copy()
            candidate[a], candidate[b] = candidate[b], candidate[a]
            count += 1
            if all(phase_table(training, candidate, 30)):
                expected.append({'labels': [a, b], 'q_sha256': digest(candidate)})
        assert entry['tested_adjacent_swaps'] == 83 and entry['compatible_true_q_adjacent_swaps'] == expected
    audit = {'schema': 'eyes-circular-seriation-diagnostic-audit-v1', 'diagnostic_sha256': sha(source),
             'checker_sha256': sha(Path(__file__)), 'plants': 8, 'adjacent_swap_outcomes_checked': count,
             'scope': 'Post-evaluation synthetic oracle only; no fitter/optimizer import or target fit.'}
    output = ROOT / 'results/circular_seriation_diagnostic_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS: source/center phase suffixes and all', count, 'adjacent swaps checked by phase enumeration')
    print('Diagnostic audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
