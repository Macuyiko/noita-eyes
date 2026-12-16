"""N53 full CALIBRATION scans only, after independent preflight admission."""
import json
import sys
import time
from pathlib import Path

import numba
import numba._dispatcher as dispatcher
import numpy as np
import numpy._core._multiarray_umath as multiarray

import check
import engine as e

HERE = Path(__file__).resolve().parent


def main():
    output = e.ROOT / 'results/source_linear.json'
    assert not output.exists(), 'Preserve original run/outcomes'
    assert (np.__version__, numba.__version__) == ('2.5.4', '0.68.1')
    pp = e.ROOT / 'results/source_linear_preflight.json'
    pa = e.ROOT / 'results/source_linear_preflight_audit.json'
    assert e.sha(pp) == 'b11ac5fc435c4c03f7b749b958a539423ec2a6b838b202c905fddcfe7e3ce8b4'
    assert e.sha(pa) == '1511299ed161c19377e7ab913839bf2546ed9c0c8583f28ce910a1eee9802ae5'
    preflight = json.loads(pp.read_text(encoding='utf-8'))
    admission = check.verify_preflight(preflight)
    frankenstein, fm = e.source('frankenstein')
    holmes, hm = e.source('holmes')
    counts = e.table(frankenstein)
    plants = [e.plant(i, frankenstein, holmes) for i in range(12)]
    keys = [p['key_sha256'] for p in plants]
    assert len(set(keys)) == 12
    for p in plants:
        e.validate_key(p['q'], p['s'])
    directory = e.ROOT / 'results/source_linear'
    directory.mkdir(exist_ok=True)
    hashes = {**preflight['hashes'], **{p.relative_to(e.ROOT).as_posix(): e.sha(p) for p in (pp, pa, Path(__file__))}}
    report = {'schema': 'eyes-source-linear-v1', 'hashes': hashes, 'pre_target_admission': admission,
              'sources': {'frankenstein': fm, 'holmes': hm},
              'coordinates': 'zero-based,header-inclusive,half-open', 'source_offsets': 'zero-based normalized ASCII-letter offsets',
              'candidate_count_per_fit': 331357, 'max_candidates_per_fit': 400000,
              'training_cells': 688, 'suffix_cells': 348, 'analysis_symbols_loaded_for_integrity_only': 1036,
              'plant_inputs': plants, 'calibration': [], 'positive_gate_passed': None,
              'target_fits': 0, 'real_control_fits': 0, 'language_fits': 0,
              'dependencies': {'python': {'version': sys.version, 'path': sys.executable, 'sha256': e.sha(sys.executable)},
                               'numpy': {'version': np.__version__, 'binary': multiarray.__file__, 'sha256': e.sha(multiarray.__file__)},
                               'numba': {'version': numba.__version__, 'binary': dispatcher.__file__, 'sha256': e.sha(dispatcher.__file__)}},
              'status_codes': {'0': 'EXACT_LINEAR_INCONSISTENT', '1': 'EXACT_FORCED_COLLISION',
                               '2': 'DETERMINED_Q_SURVIVOR', '3': 'LINEAR_UNKNOWN'},
              'full_scans_completed': 0, 'candidate_tests': 0, 'run_status': 'RUNNING_CALIBRATION_ONLY'}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    # Compile outside full scan timing; no truth is passed into the scanner.
    descriptors, forms = e.describe(plants[0]['raw'])
    e.scan(counts, descriptors, forms, 1036, 0)
    for i, p in enumerate(plants):
        prefix_labels = sorted({c for row in p['raw'].values() for c in row[:2 * len(row) // 3]})
        entry = {'index': i, 'source': p['source'], 'prefix_raw_labels': prefix_labels,
                 'prefix_coverage': len(prefix_labels), 'fit': None}
        if prefix_labels != list(range(83)):
            entry['status'] = 'UNKNOWN_COVERAGE'
            report['calibration'].append(entry)
            save()
            print('Plant', i, entry['status'], len(prefix_labels), flush=True)
            continue
        entry['status'] = 'RUNNING'
        report['calibration'].append(entry)
        save()
        try:
            descriptors, forms = e.describe(p['raw'])
            started = time.monotonic()
            statuses, complete = e.scan(counts, descriptors, forms, 1036, 400000)
            elapsed = time.monotonic() - started
            destination = directory / f'plant_{i}_statuses.bin'
            assert not destination.exists()
            destination.write_bytes(statuses.tobytes())
            survivors = np.flatnonzero(statuses >= 2).tolist()
            offset = survivors[0] if survivors else None
            recovered = e.recover(counts, offset, descriptors, forms) if offset is not None else None
            # Key and source selection are complete BEFORE any suffix evaluation.
            frozen_hash = e.digest({'source_offset': offset, 'key': recovered})
            evaluation = e.evaluate(p, offset, recovered)
            entry['fit'] = {'complete': bool(complete), 'candidates_tested': len(statuses), 'elapsed_seconds': elapsed,
                            'statuses_path': destination.relative_to(e.ROOT).as_posix(), 'statuses_sha256': e.sha(destination),
                            'status_counts': {str(code): int(np.count_nonzero(statuses == code)) for code in range(4)},
                            'survivors': survivors, 'selected_offset': offset, 'recovered': recovered,
                            'frozen_selection_sha256': frozen_hash, 'evaluation': evaluation}
            entry['status'] = 'FINISHED' if complete else 'UNKNOWN_BUDGET'
            report['candidate_tests'] += len(statuses)
            report['full_scans_completed'] += int(complete)
            save()
            print('Plant', i, p['source'], entry['status'], 'counts', entry['fit']['status_counts'],
                  'first', offset, 'true', p['offset'], 'gate', evaluation['gate_passed'],
                  'seconds', round(elapsed, 3), flush=True)
        except Exception as exc:
            entry['status'] = 'ERROR'
            entry['error'] = repr(exc)
            report['run_status'] = 'ERROR_CALIBRATION_INCOMPLETE_NO_TARGET_FITS'
            save()
            raise
    report['positive_gate_passed'] = all(e['status'] == 'FINISHED' and e['fit']['evaluation']['gate_passed'] for e in report['calibration'][:8])
    report['run_status'] = 'FINISHED_CALIBRATION_ONLY_INDEPENDENT_FULL_AUDIT_PENDING'
    save()
    print('Positive gate:', report['positive_gate_passed'], '; target/real-control fits:', report['target_fits'], report['real_control_fits'])
    print('Result SHA256:', e.sha(output))


if __name__ == '__main__':
    main()
