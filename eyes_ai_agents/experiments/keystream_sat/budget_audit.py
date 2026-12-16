"""Post-evaluation budget audit. Never imports a solver or reruns a fit."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    source = ROOT / 'results/keystream_sat.json'
    independent = ROOT / 'results/keystream_sat_audit.json'
    report = json.loads(source.read_text())
    checked = json.loads(independent.read_text())
    assert checked['report_sha256'] == sha(source)
    assert not report['target_admitted'] and 'target' not in report and report['controls'] == []
    assert len(report['full_plants']) == 8 and len(checked['full_plants']) == 8
    records = []
    for i, (plant, audit) in enumerate(zip(report['full_plants'], checked['full_plants'])):
        fit = plant['fit']
        assert plant['index'] == i and fit['status'] == 'UNKNOWN' and audit['status'] == 'UNKNOWN_RETAINED'
        assert fit['conflict_budget'] == 20000 and fit['wall_limit_seconds'] == 120
        conflicts = fit['statistics']['conflicts']
        records.append({'index': i, 'status': fit['status'], 'requested_conflict_cap': 20000,
                        'recorded_conflicts': conflicts, 'exceeds_requested_cap': conflicts > 20000,
                        'wall_seconds': fit['wall_seconds'], 'wall_limit_seconds': 120,
                        'cnf_sha256': fit['cnf_sha256']})
    result = {'schema': 'eyes-keystream-sat-post-budget-audit-v1', 'report_sha256': sha(source),
              'independent_audit_sha256': sha(independent), 'budget_checker_sha256': sha(Path(__file__)),
              'fits': records, 'requested_conflict_budget_compliant': not any(x['exceeds_requested_cap'] for x in records),
              'target_fits': 0, 'control_fits': 0,
              'outcome': 'INCOMPLETE_CAPABILITY_AND_CONFLICT_BUDGET_DEFECT',
              'boundary': 'Original files unchanged.No refit.No cipher exclusion or recovery from UNKNOWN.'}
    output = ROOT / 'results/keystream_sat_budget_audit.json'
    assert not output.exists(), 'Preserve original post-evaluation budget audit'
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Requested conflict budget compliant:', result['requested_conflict_budget_compliant'])
    print('Budget audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
