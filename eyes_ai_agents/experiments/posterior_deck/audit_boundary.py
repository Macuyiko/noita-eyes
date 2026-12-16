"""Additional independent N57 prefix-only worker/process artifact audit."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    path = ROOT / 'results/posterior_deck.json'
    report = json.loads(path.read_text())
    assert len(report['datasets']) == len(report['fixtures']) == 8
    checked_files, completed, timeout = 0, 0, 0
    for i, (fixture, dataset) in enumerate(zip(report['fixtures'], report['datasets'])):
        for relative, expected in dataset['files'].items():
            assert sha(ROOT / relative) == expected
            checked_files += 1
        base = ROOT / f'results/posterior_deck_work/dataset_{i}_'
        prefix_path = Path(str(base) + 'input.json')
        worker_path = Path(str(base) + 'worker.json')
        log_path = Path(str(base) + 'worker.log')
        inp = json.loads(prefix_path.read_text())
        assert set(inp) == {'raw_prefixes', 'dataset_index'} and inp['dataset_index'] == i
        assert inp['raw_prefixes'] == [row[:2 * len(row) // 3] for row in fixture['raw']]
        assert sum(map(len, inp['raw_prefixes'])) == 688
        assert dataset['reaped'] and log_path.read_text().splitlines()[0] == 'READY'
        if dataset['status'] == 'FINISHED':
            worker = json.loads(worker_path.read_text())
            assert worker['dataset_index'] == i and worker['status'] == 'FINISHED'
            assert worker['model_sha256'] == report['model_sha256']
            assert worker['restarts'] == dataset['restarts']
            assert worker['elapsed_seconds'] == dataset['elapsed_seconds'] <= 600
            assert dataset['exit_code'] == 0
            # Worker cannot have made accuracy/ground-truth/suffix based selections.
            assert set(worker) == {'dataset_index', 'status', 'model_sha256', 'restarts', 'elapsed_seconds'}
            completed += 1
        else:
            assert dataset['status'] == 'UNKNOWN_TIMEOUT'
            assert dataset['requested_seconds'] == 600 and dataset['selected'] is None
            assert dataset['exit_code'] != 0
            timeout += 1
        if dataset['status'] == 'FINISHED':
            best = dataset['selected']
            truth_position = {c: j for j, c in enumerate(fixture['initial'])}
            relative = [truth_position[c] for c in best['Q']]
            kendall = sum(relative[a] > relative[b] for a in range(83) for b in range(a + 1, 83))
            assert dataset['Q_kendall_distance'] == kendall
            assert dataset['F_matches_nonzero'] == sum(a == b for a, b in zip(best['F'][1:], fixture['F'][1:]))
    audit_path = ROOT / 'results/posterior_deck_boundary_audit.json'
    assert not audit_path.exists()
    audit = {'status': 'PASS_WORKER_ARTIFACT_BOUNDARY', 'result_sha256': sha(path),
             'checker_sha256': sha(__file__), 'hashed_worker_files': checked_files,
             'completed_workers': completed, 'timed_out_workers': timeout,
             'prefix_cells_each': 688, 'truth_or_suffix_fields_in_worker_inputs': 0,
             'scope': 'Saved prefix-only process inputs, original worker states/logs, deadlines/exit/reap records and diagnostic key comparisons. Not OS sandbox attestation or replay of all rejected proposals.'}
    audit_path.write_text(json.dumps(audit, indent=2) + '\n')
    print('PASS independent worker boundary audit', sha(audit_path))


if __name__ == '__main__':
    main()
