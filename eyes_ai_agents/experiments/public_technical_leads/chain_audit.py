"""N59 supplemental source-chain guard; preserves the original audit unchanged."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
EXPECTED = {
    'authored_25cell_mechanism_and_its_report_port': ['A01', 'A02', 'A05', 'A06', 'A07', 'A08'],
    'scratchpad_unsupported_key_recovery_blocker': ['A03'],
    'blog_clock_causal_inference': ['A04'],
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate(chains):
    assert set(chains) == set(EXPECTED)
    for name, sources in EXPECTED.items():
        assert chains[name]['sources'] == sources
        assert chains[name]['reviewed_support_units'] == 1
    assert sum(len(value['sources']) for value in chains.values()) == 8
    assert sum(value['reviewed_support_units'] for value in chains.values()) == 3


def main():
    original_path = ROOT / 'results/public_technical_leads_audit.json'
    original = json.loads(original_path.read_text())
    for path, expected in original['hashes'].items():
        assert sha(ROOT / path) == expected
    chains = {name: {'sources': sources, 'reviewed_support_units': 1} for name, sources in EXPECTED.items()}
    validate(chains)
    # The original negative checked duplicate IDs, not counterfeit independence weights.
    # This additional test covers the latter without rewriting the original audit.
    bad = copy.deepcopy(chains)
    bad['authored_25cell_mechanism_and_its_report_port']['reviewed_support_units'] = 6
    try:
        validate(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError('Copied-port/source files counted as six independent confirmations')
    bodies = {f'A{i:02d}': (HERE / f'sources/A{i:02d}.body').read_text(encoding='utf-8-sig') for i in range(1, 9)}
    assert 'https://git.ignore.pl/noita-eyes' in bodies['A01']
    assert 'https://git.ignore.pl/noita-eyes' in bodies['A02']
    assert 'from eye_mystery.public_automaton import' in bodies['A07']
    assert 'public-automaton' in bodies['A08'] or 'public_automaton' in bodies['A08']
    output = ROOT / 'results/public_technical_leads_chain_audit.json'
    assert not output.exists()
    record = {'status': 'PASS_REVIEWED_SOURCE_CHAIN_GUARD', 'original_audit_sha256': sha(original_path),
              'checker_sha256': sha(__file__), 'reviewed_chains': chains,
              'negative_fixture': 'six_source_port_files_as_six_independent_confirmations',
              'coverage_note': 'Original negative was an ID-duplication test; this separately adds reviewed support-unit grouping. Neither authenticates historical authorship or proves exhaustive source genealogy.'}
    output.write_text(json.dumps(record, indent=2) + '\n')
    print('PASS supplemental source-chain guard', sha(output))


if __name__ == '__main__':
    main()
