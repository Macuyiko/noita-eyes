"""N54 independent audit entry point with disclosed N53namespace binding.

Original preflight/check files are preserved; no producer imports or new fits.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.kalevala_source import check as independent
from experiments.source_linear import check as intended

HERE = Path(__file__).resolve().parent


def binding():
    auditor = independent.prior_audit
    before = auditor.check
    record = {'original_audit_status': 'EXIT1_AMBIGUOUS_TOPLEVEL_CHECK_IMPORT',
              'before_module_path': str(Path(before.__file__).resolve()),
              'before_module_sha256': independent.sha(before.__file__),
              'intended_module_path': str(Path(intended.__file__).resolve()),
              'intended_module_sha256': independent.sha(intended.__file__),
              'original_n53_auditor_sha256': independent.sha(auditor.__file__),
              'scope': 'Only imported module reference; no source/results/model/gate edits.'}
    assert record['intended_module_sha256'] == '1b7b82fc3d3adaeffcaeb53321dda52fe926ebd6cbd05d91a967e90988dfefa0'
    assert record['original_n53_auditor_sha256'] == '4e1ffa0cb145b6e3e97d69d0c0369cad9a72e940ed83faa9cdefbf5ece9c0a30'
    auditor.check = intended
    assert auditor.check is intended
    return record


def preflight():
    output = ROOT / 'results/kalevala_source_preflight_audit.json'
    assert not output.exists(), 'Preserve original separate audit'
    resolution = binding()
    path = ROOT / 'results/kalevala_source_preflight.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    result = independent.preflight_check(report)
    audit = {'schema': 'eyes-kalevala-independent-preflight-audit-v1', 'preflight_sha256': independent.sha(path),
             'auditor_sha256': independent.sha(Path(__file__)), 'namespace_note_sha256': independent.sha(HERE / 'AUDIT_NAMESPACE.md'),
             'namespace_resolution': resolution, 'checks': result,
             'new_selected_fits': 0, 'target_fits': 0}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N54 independent pre-target checks with explicit intended-checker import binding')
    print(result)
    print('Audit SHA256:', independent.sha(output))


if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] == 'preflight'
    preflight()
