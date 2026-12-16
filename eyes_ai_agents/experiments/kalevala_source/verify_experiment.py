"""N54 independent all-offset result audit; intended legacy namespace is explicit."""
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.source_linear import check as intended

# Preload before legacy N53auditor imports; original failed invocations remain preserved.
sys.modules['check'] = intended
from experiments.kalevala_source import check as independent

HERE = Path(__file__).resolve().parent


def main():
    output = ROOT / 'results/kalevala_source_audit.json'
    assert not output.exists(), 'Preserve original full audit'
    path = ROOT / 'results/kalevala_source.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    assert report['schema'] == 'eyes-kalevala-source-v1' and report['run_status'] == 'FINISHED_INDEPENDENT_FULL_AUDIT_PENDING'
    for relative, value in report['hashes'].items():
        assert independent.sha(ROOT / relative) == value, relative
    assert independent.sha(intended.__file__) == '1b7b82fc3d3adaeffcaeb53321dda52fe926ebd6cbd05d91a967e90988dfefa0'
    assert independent.prior_audit.check is intended
    values, manifest = independent.source_check()
    pp = ROOT / 'results/kalevala_source_preflight.json'
    ap = ROOT / 'results/kalevala_source_preflight_audit.json'
    rp = ROOT / 'results/kalevala_source_namespace_resolution.json'
    assert independent.sha(ap) == report['admission_audit_sha256'] == 'b74e69c5719a8e6d391cd349019be56164ad976a2fc860094b783179c4389521'
    assert independent.sha(rp) == '1ce24fcef5cdfee6e95b99b754929f6f7dc6e2e11ccfb02f90a2d810525f91c7'
    admission = json.loads(ap.read_text(encoding='utf-8'))
    resolution = json.loads(rp.read_text(encoding='utf-8'))
    assert admission['preflight_sha256'] == independent.sha(pp)
    assert resolution['bootstrap_sha256'] == independent.sha(HERE / 'audit_resolved.py')
    assert resolution['unchanged_audit_sha256'] == independent.sha(HERE / 'audit.py')
    assert resolution['namespace_note_sha256'] == independent.sha(HERE / 'AUDIT_NAMESPACE.md')
    assert admission['namespace_note_sha256'] == resolution['namespace_note_sha256']
    calibration = independent.preflight_check(json.loads(pp.read_text(encoding='utf-8')))
    assert calibration == admission['checks'] and calibration['calibration_gate_passed']
    corpus_path = ROOT / 'data/corpus.json'
    assert independent.sha(corpus_path) == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw = json.loads(corpus_path.read_text(encoding='utf-8'))['full']
    corpus = {name: raw[name] for name in independent.NAMES}
    assert tuple(map(len, corpus.values())) == independent.LENGTHS
    assert report['analysis_symbols_loaded'] == 1036 and report['training_cells'] == 688 and report['suffix_cells'] == 348
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open'
    assert report['candidate_offsets_per_dataset'] == len(values) - 1036 + 1 == 641990
    assert report['budget_per_dataset'] == 2000000
    controls = independent.raw_controls(corpus)
    assert len(report['cases']) == 17
    cases, total, linear_calls = [], 0, 0
    for i, (data, entry) in enumerate(zip([corpus] + [c[0] for c in controls], report['cases'])):
        label = 'target' if i == 0 else f'control_{i - 1}'
        assert entry['label'] == label
        if i:
            assert entry['permutations_sha256'] == independent.digest(controls[i - 1][1])
        summary = independent.fit_check(data, values, entry['fit'])
        assert entry['fit']['complete'] and not entry['fit']['survivors']
        assert entry['status'] == 'EXACT_NO_SOURCE_OFFSET' and entry['evaluation'] is None
        assert entry['fit']['status_counts'] == {'0': 641990, '1': 0, '2': 0, '3': 0, '4': 0}
        total += summary['offsets_checked']
        linear_calls += entry['fit']['linear_calls']
        cases.append(dict(label=label, **summary))
        print('Verified', label, 'all', summary['offsets_checked'], 'offsets rejected by source equality', flush=True)
    assert report['dataset_candidate_tests'] == total == 10913830
    assert report['target_linear_calls'] == report['control_linear_calls'] == linear_calls == 0
    assert report['target_key'] is None and report['original_audit_failures_preserved']
    target = report['cases'][0]['fit']
    target_witnesses = np.frombuffer((ROOT / target['witnesses_path']).read_bytes(), dtype='<u2')
    original_positions = [r['source_positions'] for r in independent.grouped(corpus)]
    assert len(report['invariances']) == 8
    invariance_checks = 0
    for i, item in enumerate(report['invariances']):
        seed = int.from_bytes(hashlib.sha256(f'N54|2026102954|rename|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff
        generator = random.Random(seed)
        perm = [0] + generator.sample(range(1, 83), 82)
        assert item['index'] == i and item['permutation'] == perm
        renamed = {name: [perm[c] for c in row] for name, row in corpus.items()}
        assert [r['source_positions'] for r in independent.grouped(renamed)] == original_positions
        p = ROOT / item['witnesses_path']
        assert independent.sha(p) == item['witnesses_sha256'] == target['witnesses_sha256']
        witness = np.frombuffer(p.read_bytes(), dtype='<u2')
        assert np.array_equal(witness, target_witnesses)
        assert item['complete'] and item['offsets_checked'] == len(witness) == 641990
        invariance_checks += len(witness)
    assert invariance_checks == report['prefilter_invariance_tests'] == 5135920
    audit = {'schema': 'eyes-kalevala-source-audit-v1', 'result_sha256': independent.sha(path),
             'auditor_sha256': independent.sha(Path(__file__)), 'checker_sha256': independent.sha(Path(independent.__file__)),
             'source_manifest_sha256': independent.sha(HERE / 'source_manifest.json'),
             'preflight_audit_sha256': independent.sha(ap), 'namespace_receipt_sha256': independent.sha(rp),
             'namespace_resolution': 'Preloaded exact experiments.source_linear.check before legacy imports; original two failed invocations preserved.',
             'preflight_checks': calibration, 'cases': cases,
             'target_control_offsets_verified': total, 'invariance_offset_values_verified': invariance_checks,
             'target_control_linear_calls': 0, 'target_key': None,
             'status': 'PASS_EXACT_SOURCE_CONJUNCTION_REJECTION_NOT_A_SOLUTION',
             'scope': 'Only pinned Crawford English text, ASCIIletters, canonical consecutive1036chunks, resetraw0/ordinaryfirstcells and shared deterministic raw-pair decoding (necessary for stated mixedautokey).',
             'not_excluded': 'Independent excerpts, other chunking/order/edition/language/normalizer/reset/header, higher-memory/dynamic ciphers, or the general Kalevala/source hypothesis.'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N54 independent source/control/ALL-offset/selected-calibration/namespace audit')
    print('Audit SHA256:', independent.sha(output))


if __name__ == '__main__':
    main()
