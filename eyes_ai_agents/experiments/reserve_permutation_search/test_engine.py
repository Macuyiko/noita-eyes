"""N50 runtime/tiny gates before any full-sized recovery solve."""
import json

import encoding as enc
import inputs
import process
import check
from encoding import ROOT, digest, sha


def negatives():
    raw = {'fixture': [1, 2]}
    ctx = enc.build(raw, 3, 2)
    key = {'top': 0, 'labels': [1, 2], 'F': [0, 1], 'A': [0, 1]}
    good = enc.assignment(ctx, key)
    clauses = list(enc.clauses(ctx))
    assert all(any(good[abs(v)] == (v > 0) for v in row) for row in clauses)
    s = ctx['base']
    records = []
    for kind in ('duplicate_top', 'active_dummy', 'nonfixed_dummy', 'invalid_reserve_permutation', 'counter'):
        bad = list(good)
        if kind == 'duplicate_top':
            bad[ctx['tops'][1]] = True
        elif kind == 'active_dummy':
            bad[enc.base.C(s, 0, 0)] = True
        elif kind == 'nonfixed_dummy':
            bad[enc.base.P(s, 0, 0)] = bad[enc.base.P(s, 1, 1)] = False
            bad[enc.base.P(s, 0, 1)] = bad[enc.base.P(s, 1, 0)] = True
        elif kind == 'invalid_reserve_permutation':
            bad[enc.base.P(s, 1, 1)] = False
        else:
            var = enc.base.D(s, 2, 1)
            bad[var] = not bad[var]
        assert not all(any(bad[abs(v)] == (v > 0) for v in row) for row in clauses)
        records.append({'kind': kind, 'assignment_sha256': digest(bad)})
    empty_key = {**key, 'A': []}
    empty = enc.assignment(ctx, empty_key)
    boundary = s['fixed_clauses'] + s['counter_clauses'] + 1 + 3 + 6
    assert all(any(empty[abs(v)] == (v > 0) for v in row) for row in clauses[:boundary])
    assert not all(any(empty[abs(v)] == (v > 0) for v in row) for row in clauses)
    records.append({'kind': 'missing_conditional_occurrence', 'assignment_sha256': digest(empty)})
    can = enc.base.canonical(empty_key)
    support, _ = enc.base.physical_support(raw, can['initial'], can['R'])
    assert not set(support) <= set(can['selectors'])
    records.append({'kind': 'physical_replay', 'key_sha256': digest(can)})
    return records


def main():
    path = ROOT / 'results/reserve_permutation_search_preflight.json'
    assert not path.exists(), 'Preserve original N50 preflight'
    report = {'schema': 'eyes-reserve-permutation-search-preflight-v1', 'hashes': check.code_hashes(),
              'prerequisite': check.prerequisite(), 'runtime': {}, 'runtime_gate_passed': None, 'tiny': [],
              'tiny_gate_passed': False, 'preflight_gate_passed': False, 'negative_fixtures': None,
              'analysis_symbols_loaded': 1036, 'target_fits': 0, 'control_fits': 0, 'control_hashes': [], 'run_status': 'running'}

    def save():
        path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    report['runtime']['zero'] = process.run({'kind': 'spin'}, 'runtime_zero', 0)
    save()
    for seconds in (1, 7):
        report['runtime'][f'spin_{seconds}'] = process.run({'kind': 'spin'}, f'runtime_spin_{seconds}', seconds)
        save()
    for seconds in (1, 7):
        report['runtime'][f'php_{seconds}'] = process.run({'kind': 'php'}, f'runtime_php_{seconds}', seconds)
        save()
    cnfs = inputs.boolean_cases()
    assert cnfs == check.boolean_cases()
    report['runtime']['boolean'] = process.run({'kind': 'boolean_batch', 'cnfs': cnfs}, 'runtime_boolean', 7)
    report['runtime_gate_passed'] = check.runtime_gate(report['runtime'])
    save()
    print('N50 runtime gate:', report['runtime_gate_passed'], flush=True)
    if report['runtime_gate_passed']:
        cases = inputs.tiny_inputs()
        assert cases == check.tiny_inputs()
        for i, case in enumerate(cases):
            raw = case['raw']
            ctx = enc.build(raw, 5, 2)
            assert ctx == check.context(raw, 5, 2)
            profile = enc.stream(ctx)
            assert profile == check.cnf_summary(ctx)
            truth_profile = None
            if case['truth'] is not None:
                p = case['truth']
                key = enc.base.conjugate(p['initial'], p['R'], p['selectors'])
                value = enc.assignment(ctx, key)
                assert value == check.assignment(ctx, key)
                truth_profile = enc.stream(ctx, value)
                assert truth_profile['violated_clauses'] == 0
            oracle = check.tiny_exists(raw)
            record = process.run({'kind': 'joint', 'raw': raw, 'n': 5, 'cap': 2}, f'tiny_{i}', 7)
            entry = {'index': i, 'raw_sha256': digest(raw), 'expected_cnf': profile, 'true_assignment_cnf': truth_profile,
                     'oracle': oracle, 'worker': record, 'key': None, 'key_sha256': None, 'validation_passed': False}
            if record['status'] == 'SAT':
                try:
                    key, value = enc.extract(ctx, record['worker']['model'])
                    assert enc.stream(ctx, value)['violated_clauses'] == 0
                    independently = check.validate_model(raw, 5, 2, record['worker']['model'], record['worker']['cnf'])
                    assert key == independently
                    entry.update({'key': key, 'key_sha256': digest(key), 'validation_passed': oracle})
                except (AssertionError, ValueError, StopIteration) as exc:
                    entry['validation_error'] = repr(exc)
            elif record['status'] == 'UNSAT_UNVERIFIED':
                entry['validation_passed'] = not oracle
            report['tiny'].append(entry)
            save()
        report['negative_fixtures'] = negatives()
        assert report['negative_fixtures'] == check.negative_fixtures()
        report['tiny_gate_passed'] = all(e['validation_passed'] for e in report['tiny'])
    report['preflight_gate_passed'] = bool(report['runtime_gate_passed'] and report['tiny_gate_passed'])
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    controls = enc.base.raw_controls(corpus)
    assert controls == check.old.old.raw_controls(corpus)
    report['control_hashes'] = [digest(raw) for raw in controls]
    report['run_status'] = 'finished;independent audit pending'
    save()
    check.audit_preflight(report)
    print('N50 preflight gate:', report['preflight_gate_passed'], flush=True)
    print('Preflight SHA256:', sha(path), flush=True)


if __name__ == '__main__':
    main()
