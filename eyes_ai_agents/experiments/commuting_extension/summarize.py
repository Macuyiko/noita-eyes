"""Read-only report of immutable N76 artifacts; no new search or fitting."""
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def main():
    result = json.loads((ROOT / 'results/commuting_extension.json').read_text())
    details_path = ROOT / result['details']
    data = json.loads(gzip.decompress(details_path.read_bytes()))
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    preflight = json.loads((ROOT / 'results/commuting_extension_preflight.json').read_text())
    for section, count in (('lattice_fixtures', 256), ('group_positives', 128), ('overlap_positives', 16),
                           ('bounded_cases', 64), ('actual_and_controls', 17), ('invariances', 16)):
        assert [case['index'] for case in data[section]] == list(range(count))
    assert (preflight['lattice_fixtures'], preflight['membership_queries'], preflight['group_positives'],
            preflight['overlap_positives'], preflight['bounded_cases']) == (256, 4096, 128, 16, 64)
    print('PASS_READ_ONLY_SCOPE_GUARD', 'all frozen fixture IDs and preregistered counts')
    print('SUMMARY', json.dumps(result['summary']))
    print('TIME', result['seconds_with_inline_checks'], 'preflight', preflight['seconds'], 'details_bytes', details_path.stat().st_size)
    for split in ('prefix', 'full'):
        case = data['actual_and_controls'][0][split]
        print('ACTUAL', split, 'edges', len(case['edges']), 'components', len(case['analysis']['components']))
        for component in case['analysis']['components']:
            if len(component['vertices']) < 2:
                continue
            certificate = component['certificate']
            print('COMPONENT', json.dumps({'vertices': component['vertices'], 'basis': component['basis'],
                  'distinct_cycle_vectors': len(component['cycles']), 'forced_pairs': len(component['forced_pairs']),
                  'certificate_sha256': digest(certificate) if certificate else None,
                  'certificate': certificate}))
            if certificate:
                print('CERTIFICATE_TERMS', json.dumps([{'coefficient': coefficient, **case['edges'][i]}
                                                       for i, coefficient in certificate['edge_coefficients']]))
        print('CONTROL_EDGE_DIFFERENCES', split, [sum(a != b for a, b in zip(case['edges'], c[split]['edges']))
                                                  for c in data['actual_and_controls'][1:]])
    print('CONTROL_CELL_DIFFERENCES', [sum(a != b for name, row in corpus.items() for a, b in zip(row, raw[name]))
                                      for raw in data['controls']])
    print('BOUNDED', dict(Counter(('SAT' if c['bounded_completion_count'] else 'BOUNDED_UNSAT',
                                  'UNIVERSAL_EXCLUDED' if c['analysis']['forced_pairs'] else 'ABSTRACT_EXTENSION_EXISTS')
                                 for c in data['bounded_cases'])))
    print('GROUP_TYPES', dict(Counter(tuple(c['moduli']) for c in data['group_positives'])))
    print('GROUP_OBSERVED_RANGE', min(len(c['nodes']) for c in data['group_positives']), max(len(c['nodes']) for c in data['group_positives']))
    print('LATTICE_MEMBERSHIP', sum(coefficients is not None for c in data['lattice_fixtures'] for _, coefficients in c['tests']), 'of4096')
    print('NEGATIVES', data['negatives'])
    for path in [ROOT / 'experiments/commuting_extension' / name for name in ('PROTOCOL.md', 'THEOREM.md', 'engine.py', 'run.py', 'check.py', 'summarize.py')] + [
                ROOT / 'results' / name for name in ('commuting_extension_preflight.json', 'commuting_extension_details.json.gz', 'commuting_extension.json', 'commuting_extension_audit.json')]:
        print('HASH', path.relative_to(ROOT).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
