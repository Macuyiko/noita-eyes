"""Separate resolution of N59 supplemental A08-provenance assertion failure."""
import copy
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.public_technical_leads.chain_audit import EXPECTED, validate

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    original_path = ROOT / 'results/public_technical_leads_audit.json'
    original = json.loads(original_path.read_text())
    for path, expected in original['hashes'].items():
        assert sha(ROOT / path) == expected
    receipts = [json.loads(p.read_text()) for p in sorted(HERE.glob('receipt_*.json'))]
    sources = {item['id']: item for receipt in receipts for item in receipt['acquisitions']}
    for item in sources.values():
        assert sha(ROOT / item['body']) == item['sha256']
    chains = {name: {'sources': members, 'reviewed_support_units': 1} for name, members in EXPECTED.items()}
    validate(chains)
    bad = copy.deepcopy(chains)
    bad['authored_25cell_mechanism_and_its_report_port']['reviewed_support_units'] = 6
    rejected = False
    try:
        validate(bad)
    except AssertionError:
        rejected = True
    assert rejected
    bodies = {identifier: (ROOT / item['body']).read_text(encoding='utf-8-sig') for identifier, item in sources.items()}
    assert 'https://git.ignore.pl/noita-eyes' in bodies['A01'] and 'https://git.ignore.pl/noita-eyes' in bodies['A02']
    assert 'from eye_mystery.public_automaton import' in bodies['A07']
    assert sources['A08']['requested_url'] == 'https://raw.githubusercontent.com/mvelzel/eye-vibe/main/README.md'
    output = ROOT / 'results/public_technical_leads_chain_audit.json'
    assert not output.exists()
    files = [Path(__file__), HERE / 'chain_audit.py', HERE / 'CHAIN_AUDIT_FAILURE.md']
    record = {'status': 'PASS_RESOLVED_REVIEWED_SOURCE_CHAIN_GUARD', 'original_audit_sha256': sha(original_path),
              'hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in files}, 'reviewed_chains': chains,
              'negative_fixture': 'six_source_port_files_as_six_independent_confirmations',
              'preserved_failure': 'chain_audit.py EXIT1 on absent A08body reference; no source changes',
              'scope': 'A08 same-repository provenance via saved URL ONLY, not direct automaton body citation. Reviewed support-unit guard, not exhaustive genealogy or historical authorship authentication.'}
    output.write_text(json.dumps(record, indent=2) + '\n')
    print('PASS separate resolved source-chain guard', sha(output))


if __name__ == '__main__':
    main()
