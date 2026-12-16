"""Explicit import bootstrap for unchanged N54/N53 audit implementations."""
import json
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiments.source_linear import check as intended


def main():
    assert sys.argv[1:] == ['preflight']
    receipt = ROOT / 'results/kalevala_source_namespace_resolution.json'
    assert not receipt.exists(), 'Preserve original namespace-resolution attempt'
    assert intended.sha(intended.__file__) == '1b7b82fc3d3adaeffcaeb53321dda52fe926ebd6cbd05d91a967e90988dfefa0'
    sys.modules['check'] = intended
    record = {'schema': 'eyes-kalevala-audit-namespace-v1',
              'bootstrap_sha256': intended.sha(Path(__file__)),
              'unchanged_audit_sha256': intended.sha(HERE / 'audit.py'),
              'namespace_note_sha256': intended.sha(HERE / 'AUDIT_NAMESPACE.md'),
              'intended_check_path': str(Path(intended.__file__).resolve()),
              'intended_check_sha256': intended.sha(intended.__file__),
              'original_failures': ['original preflight EXIT1 ambiguous check import', 'audit.py EXIT1 circular import'],
              'binding': 'sys.modules[check]=experiments.source_linear.check BEFORE unchanged auditor import',
              'new_selected_scans': 0, 'source_files_modified_by_bootstrap': 0}
    receipt.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    sys.argv = [str(HERE / 'audit.py'), 'preflight']
    runpy.run_path(str(HERE / 'audit.py'), run_name='__main__')
    print('Namespace-resolution receipt SHA256:', intended.sha(receipt))


if __name__ == '__main__':
    main()
