r"""One-time, bounded import. Reads legacy files; writes ONLY inside this new repo.

Usage: python -B tools/import_legacy.py C:\path\to\old\eyes
No old code is executed. Existing destination files are never overwritten.
This is provenance plumbing, not evidence that the historical claims are true.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eyes import NAMES, parse_transcription, validate, partial_bijection
from audit import baseline

PREFIX = ('clean_gak/attack/community_repro/align_isomorph_results/'
          'game_prefix_20261003/canonical_hint477_strict_revalidation_v108/prefix_candidate.json')
FULL = 'clean_gak/attack/community_repro/submitted_keys/first_26_verified.json'
RELATIONS = 'petri/results/noita_isomorph_permutation_20261017_v3.json'
COPIES = {
    'messages.txt': 'data/raw/messages.txt',
    'east.webp': 'data/raw/east.webp',
    'west.webp': 'data/raw/west.webp',
    'petri/ciphertext_codewarrior0.json': 'data/reference_trigrams.json',
    PREFIX: 'evidence/prefix_fit.json',
    FULL: 'evidence/full_fit.json',
}
ARCHIVE = {
    'main.py': 'Legacy parser; new parser is independently implemented and cross-checked.',
    'glyph_transcription_audit.py': 'Optional image retranscription implementation; not run here.',
    'glyph_transcription_results.json': 'Historical pixel audit report; not rerun here.',
    'clean_gak/attack/community_repro/data.json': 'Full numeric corpus plus HYPOTHESIZED shared plaintext classes.',
    'petri/NEW_MECHANISM_PRIOR_ART_20261024.md': 'Petri-only family inventory; claims require scope and capability audit.',
    'RESEARCH_LOG.md': 'Large historical log; retrieve relevant entries only, never preload.',
    'GAK_SOLVER_HANDOFF.md': 'Conditional mathematical and solver claims; audit assumptions before reuse.',
    'publication/eyes_structural_packet_v1/README.md': 'Older bounded structural summary; not a current solve claim.',
    'publication/eyes_structural_packet_v1/EVIDENCE_MANIFEST.json': 'Older packet hashes and source references.',
    'petri/results/lpkp83_20261024_v1/merge_from_key.json': 'Retired working merge; source differs from retained prefix witness.',
    'clean_gak/attack/community_repro/align_isomorph_results/game_prefix_20261003/stochastic_verified_partial477_v97/prefix_candidate.json': 'Candidate whose rendered prefixes match retired merge; unknown-row IDs differ.',
    'petri/homophone_tally.py': 'Unvalidated homophone inference; dependent-window support and weak null.',
    'petri/freq_fit.py': 'Degenerate objective favors e; not a valid homophone confirmation.',
    'petri/freq_shape.py': 'Invariant-total control; cannot validate row decomposition.',
    'petri/header_two_bank.py': 'Loader points to a masked fixture, NOT the full ciphertext.',
    'petri/results/noita_input_bank_real_masked_20261017_v1/masked_training_fixture.json': 'Masked W1 plus hypothesized plaintext groups; never use as canonical corpus.',
    'petri/MECHANISM_STATUS_20261025.md': 'Overstated mechanism/plaintext claims; not inherited as facts.',
    RELATIONS: 'Source coordinates only; selected partial maps independently recomputed.',
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(relative, raw):
    path = ROOT / relative
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError('write outside destination refused')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(raw)


def write_json(relative, data):
    write_new(relative, (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode('utf-8'))


def write_csv(relative, fields, rows):
    import io
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    write_new(relative, stream.getvalue().encode('utf-8'))


def main(source):
    source = source.resolve()
    if source == ROOT or ROOT.is_relative_to(source) or source.is_relative_to(ROOT):
        raise ValueError('source and destination must be separate directory trees')
    snapshots = {}
    def read_old(relative):
        path = source / relative
        if not path.resolve().is_relative_to(source):
            raise ValueError('source path escaped archive')
        raw = path.read_bytes()
        snapshots[relative] = digest(raw)
        return raw

    # Preflight every import before writing. No best-effort silent omissions.
    inputs = {old: read_old(old) for old in COPIES}
    for old in ARCHIVE:
        if old not in inputs:
            read_old(old)
    for destination in list(COPIES.values()) + [
            'provenance.json', 'archive_index.csv', 'data/corpus.json',
            'data/relations.json', 'results/baseline.json', 'ledger.csv', 'SHA256SUMS.txt']:
        if (ROOT / destination).exists():
            raise FileExistsError(f'refusing to overwrite {destination}')

    for old, destination in COPIES.items():
        write_new(destination, inputs[old])
    corpus, _ = parse_transcription()
    validate(corpus)
    reference = json.loads(inputs['petri/ciphertext_codewarrior0.json'])['full']
    community = json.loads(read_old('clean_gak/attack/community_repro/data.json'))['full']
    if corpus != reference or corpus != community:
        raise ValueError('legacy representations disagree; investigate, do not select one')
    write_json('data/corpus.json', {
        'schema': 'eyes-full-ciphertext-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'names': list(NAMES), 'full': corpus,
    })

    historical = json.loads(read_old(RELATIONS))['relations']
    windows = []
    for relation in historical:
        row = relation['relation']
        a, i, b, j, length = row
        if (a not in corpus or b not in corpus or min(i, j) < 0 or length < 9
                or i + length > len(corpus[a]) or j + length > len(corpus[b])):
            continue
        left, right = corpus[a][i:i + length], corpus[b][j:j + length]
        if left != right and partial_bijection(left, right) is not None and row not in windows:
            windows.append(row)
        if len(windows) == 12:
            break
    if not windows:
        raise ValueError('no verifiable relation examples')
    write_json('data/relations.json', {
        'schema': 'eyes-ciphertext-window-examples-v1',
        'source': RELATIONS,
        'selection': 'First at most 12 distinct nonliteral valid isomorphs of length >=9 in legacy record order. Descriptive examples, not an exhaustive or independent discovery.',
        'coordinates': 'zero-based, header-inclusive; [panel_a,start_a,panel_b,start_b,length]',
        'plaintext_equalities_asserted': False, 'windows': windows,
    })

    # Verify the corrected row-ID provenance without importing old execution code.
    merge_path = 'petri/results/lpkp83_20261024_v1/merge_from_key.json'
    actual_path = ('clean_gak/attack/community_repro/align_isomorph_results/'
                   'game_prefix_20261003/stochastic_verified_partial477_v97/prefix_candidate.json')
    merge = json.loads(read_old(merge_path))['candidate_text']
    actual = json.loads(read_old(actual_path))
    def rendered(key):
        letters = {r: letter for letter, r in key['letter_to_operation_row'].items()}
        return {name: ''.join(letters.get(r, f'[{r}]') for r in rows[1:])
                for name, rows in key['plaintexts'].items()}
    if rendered(actual) != merge or rendered(json.loads(inputs[PREFIX])) == merge:
        raise ValueError('row-ID provenance correction did not reproduce')
    masked_path = 'petri/results/noita_input_bank_real_masked_20261017_v1/masked_training_fixture.json'
    masked = json.loads(read_old(masked_path))
    if masked['full']['W1'] != corpus['W1'][:64]:
        raise ValueError('masked-W1 correction did not reproduce')

    write_json('provenance.json', {
        'schema': 'eyes-restart-provenance-v1', 'created': '2026-10-25',
        'legacy_root_at_import': str(source),
        'trust_boundary': 'Byte-preserved local archive inputs. Upstream independence, authorship, game-build authenticity, and redistribution licenses are not established by copying or hashes.',
        'numeric_reference_attribution': json.loads(inputs['petri/ciphertext_codewarrior0.json'])['_source'],
        'copied_inputs': [
            {'source': old, 'destination': destination,
             'sha256': digest(inputs[old]), 'bytes': len(inputs[old])}
            for old, destination in COPIES.items()],
        'derived_corpus': {'path': 'data/corpus.json',
                           'recipe': 'eyes.parse_transcription; checked exactly against two legacy numeric files; no shared plaintext groups imported'},
        'migration_corrections_checked': {
            'retired_merge_matches_stochastic_v97_rendering': True,
            'retained_prefix_key_rendering_differs': True,
            'masked_W1_equals_full_W1_first_64': True,
            'scope': 'Migration-time byte/structure checks only; full historical tests not repeated.'},
    })
    write_csv('archive_index.csv', ['path', 'sha256', 'trust', 'purpose'], [
        {'path': old, 'sha256': snapshots[old], 'trust': 'RETRIEVAL_ONLY_NOT_VALIDATED',
         'purpose': purpose} for old, purpose in ARCHIVE.items()])

    rows = [
        ('B01', 'Corpus transcription and triangular reading', 'OBSERVED',
         'Nine local glyph blocks; chosen read order; 1036 full symbols.',
         'results/baseline.json', 'New imagery or independently authenticated transcription discrepancy.'),
        ('B02', 'Literal copies and equality-pattern windows', 'OBSERVED',
         'Ciphertext structure only; selected partial maps; no plaintext equalities.',
         'results/baseline.json', 'New corpus or a proposed explanatory model.'),
        ('B03', '26-operation ordinary deck fit', 'COMPATIBLE',
         'Frozen legacy key replays 1036 cells; no established letter mapping or prediction.',
         'evidence/full_fit.json', 'Independent prediction or historical construction evidence.'),
        ('B04', '42-operation ordinary deck prefix fit', 'FAILED_EXTENSION',
         'Frozen key replays 477 fitted cells; unavailable operation at next cell of every panel. This key fails, not the whole deck family.',
         'results/baseline.json', 'A separately evaluated candidate with frozen held-out predictions.'),
        ('C01', 'Candidate row-number interchangeability', 'INVALID_TEST',
         'Retired merge and analyzed canonical key have different unknown-row identifiers.',
         'provenance.json', 'Exact key-specific mapping and provenance audit.'),
        ('C02', 'Homophone induction from near-repeated fitted windows', 'INVALID_TEST',
         'Dependent overlapping support and a null destroying repeated contexts; claimed letters not secured.',
         'docs/CORRECTIONS.md', 'Context-preserving calibration and genuinely held-out letter prediction.'),
        ('C03', 'Naive frequency-fit and row-decomposition controls', 'INVALID_TEST',
         'Objective favors e; later control preserves measured total. No alphabet exclusion.',
         'docs/CORRECTIONS.md', 'Nondegenerate matched-fit control and independent target.'),
        ('C04', 'Masked fixture used as canonical corpus', 'INVALID_TEST',
         'Legacy fixture W1 has 64 instead of 103 symbols; plaintext groups are hypotheses.',
         'provenance.json', 'Rebuild any dependent experiment from full ciphertext and explicit hypotheses.'),
        ('H01', 'Bounded deck/group/mechanical and bank families', 'REPORTED_UNAUDITED',
         'Many policy-conditional results in Petri inventory; do not inherit blanket exclusions.',
         'archive:petri/NEW_MECHANISM_PRIOR_ART_20261024.md', 'Read exact model, capability gate, policy, and certificate before avoiding or repeating a search.'),
        ('H02', 'Source-text and authoring-structure investigations', 'REPORTED_UNAUDITED',
         'Older structural publication and research log; no source identification adopted here.',
         'archive:publication/eyes_structural_packet_v1/README.md', 'Reproduce relevant claim and account for selection/multiple testing.'),
        ('H03', 'Conditional permutation boundary theorems and solver lessons', 'REPORTED_UNAUDITED',
         'GAK handoff contains model- and crib-conditional deductions; not ciphertext-only truths.',
         'archive:GAK_SOLVER_HANDOFF.md', 'Audit theorem assumptions, coordinate conversions, and dependency on supplied cribs.'),
        ('H04', 'Glyph image retranscription', 'REPORTED_UNAUDITED',
         'Legacy pixel report says exact match. Images retained, but pixel extraction not rerun in stdlib baseline.',
         'archive:glyph_transcription_results.json', 'Independent visual/pixel transcription; authenticate upstream image source.'),
        ('O01', 'Historical mechanism, key, plaintext and language', 'UNRESOLVED',
         'No family privileged; retained fits do not identify an actual solution.',
         'docs/FACTS.md', 'Distinguishing prediction, independently replayed complete mechanism/key, and established plaintext meaning.'),
    ]
    fields = ['id', 'family_or_question', 'status', 'scope', 'evidence', 'revisit_condition']
    write_csv('ledger.csv', fields, [dict(zip(fields, row)) for row in rows])
    result = baseline()
    prefix, full = result['witnesses']['prefix_fit'], result['witnesses']['full_fit']
    if (prefix['fitted_cells'] != 477 or full['fitted_cells'] != 1036
            or not full['frozen_key_decodes_all']
            or any(p['first_unavailable_position'] != p['fitted_length']
                   for p in prefix['panels'].values())):
        raise ValueError('expected fitted-witness scope did not reproduce')
    write_json('results/baseline.json', result)

    # All paths touched in the legacy tree were read only. Detect source changes.
    for relative, expected in snapshots.items():
        if digest((source / relative).read_bytes()) != expected:
            raise ValueError(f'legacy source changed during import: {relative}')
    files = sorted(path for path in ROOT.rglob('*') if path.is_file()
                   and '.git' not in path.parts and '__pycache__' not in path.parts
                   and path.name != 'SHA256SUMS.txt')
    manifest = ''.join(f'{digest(path.read_bytes())}  {path.relative_to(ROOT).as_posix()}\n'
                       for path in files)
    write_new('SHA256SUMS.txt', manifest.encode('utf-8'))
    print(f'Imported {len(COPIES)} exact files; {len(windows)} recomputed relation examples; '
          f'{len(rows)} ledger entries. {len(files)} files hash-pinned.')
    print('Legacy inputs unchanged. Run python -B verify.py before using this baseline.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
