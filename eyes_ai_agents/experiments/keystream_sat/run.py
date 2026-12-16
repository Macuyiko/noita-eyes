"""N31 gated global SAT fits. No plaintext-language search or old framework."""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus
from experiments.keystream_sat import model
from experiments.keystream_sat.proof import verify, ProofError
from experiments.keystream_sat.certificate import derive
from pysat.solvers import Glucose3

SEED = 2026102730
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prefix(raw):
    return {n: row[:len(row) * 2 // 3] for n, row in raw.items()}


def oracle(raw, n, cap):
    for q in itertools.permutations(range(n)):
        if all(any(all((q[row[i]] + k) % n < cap for row in raw.values() if i < len(row))
                   for k in range(n)) for i in range(max(map(len, raw.values())))):
            return True
    return False


def check_witness(fit, raw, n, cap):
    q, keys = fit['q'], fit['keystream']
    assert sorted(q) == list(range(n)) and q[0] == 0 and 1 <= q[1] <= n // 2
    assert len(keys) == max(map(len, raw.values()))
    assert all((q[c] + keys[i]) % n < cap for row in raw.values() for i, c in enumerate(row))


def tiny(index):
    rng = random.Random(SEED + index)
    cap = index % 2 + 1
    if index == 0:
        return 2, {'A': [0, 1, 2], 'B': [1, 2, 0]}
    if index < 32:
        return cap, {name: [rng.randrange(5) for _ in range(7)] for name in ('A', 'B')}
    q = rng.sample(range(5), 5)
    keys = [rng.randrange(5) for _ in range(7)]
    inverse = [q.index(p) for p in range(5)]
    return cap, {name: [inverse[(rng.randrange(cap) - k) % 5] for k in keys] for name in ('A', 'B')}


def cycle(index):
    n = 5 if index < 16 else 7
    order = random.Random(SEED + 100 + index).sample(range(n), n)
    raw = {'A': order, 'B': order[1:] + order[:1]}
    q = [order.index(c) for c in range(n)]
    q, _, _ = model.normalize(q, [], n, 2)
    return n, raw, q


def boolean_case(index):
    rng = random.Random(SEED + 200 + index)
    if index < 32:
        return [[v if rng.randrange(2) else -v for v in rng.sample(range(1, 7), 3)] for _ in range(24)]
    rows = [[-v if assignment & (1 << (v - 1)) else v for v in range(1, 7)] for assignment in range(64)]
    if index % 2:
        rows.pop()
    rng.shuffle(rows)
    return rows


def gates():
    report = {'tiny': [], 'cycles': [], 'boolean': []}
    for i in range(64):
        cap, raw = tiny(i)
        expected = oracle(raw, 5, cap)
        fit = model.solve(raw, 5, cap)
        assert fit['status'] != 'UNKNOWN'
        assert expected == (fit['status'] == 'SAT')
        if expected:
            check_witness(fit, raw, 5, cap)
        else:
            verify(model.build(raw, 5, cap)['clauses'], fit['proof_lines'])
        report['tiny'].append({'cap': cap, 'raw': raw, 'oracle_sat': expected, 'fit': fit})
    for i in range(32):
        n, raw, q = cycle(i)
        fit = model.solve(raw, n, 2)
        assert fit['status'] == 'SAT' and fit['q'] == q
        check_witness(fit, raw, n, 2)
        report['cycles'].append({'n': n, 'raw_sha256': digest(raw), 'planted_q': q, 'fit': fit,
                                 'frozen_difference_sha256': digest([[(q[b] - q[a]) % n for b in range(n)] for a in range(n)])})
    for i in range(64):
        clauses = boolean_case(i)
        satisfying = [assignment for assignment in range(64) if all(any(bool(assignment & (1 << (abs(x) - 1))) == (x > 0) for x in row) for row in clauses)]
        with Glucose3(bootstrap_with=clauses, with_proof=False) as solver:
            sat = solver.solve()
            assert sat == bool(satisfying)
            candidate = derive(clauses) if not sat else None
            lines = candidate.pop('proof_lines') if candidate is not None else None
        if not sat:
            verify(clauses, lines)
            invalid = [line for line in lines if line.strip() != '0']
        else:
            first = satisfying[0]
            bad_literal = -1 if first & 1 else 1
            invalid = [str(bad_literal) + ' 0', '0']
        try:
            verify(clauses, invalid)
        except ProofError:
            pass
        else:
            raise AssertionError('invalid proof accepted')
        report['boolean'].append({'clauses_sha256': digest(clauses), 'sat': sat, 'proof_lines': lines,
                                   'certificate_production': candidate, 'invalid_proof_rejected': True})
    return report


def full_plant(index):
    rng = random.Random(SEED + 300 + index)
    q = rng.sample(range(83), 83)
    keys = [rng.randrange(83)]
    for _ in range(max(LENGTHS) - 1):
        keys.append((keys[-1] + rng.randrange(30, 54)) % 83)
    plain = {name: [rng.randrange(30) for _ in range(length)] for name, length in zip(NAMES, LENGTHS)}
    inverse = [q.index(p) for p in range(83)]
    raw = {name: [inverse[(p - keys[i]) % 83] for i, p in enumerate(row)] for name, row in plain.items()}
    return q, keys, plain, raw


def suffix_diagnostic(raw, q, keys):
    known, supported, unknown = 0, 0, 0
    for row in raw.values():
        for i in range(len(row) * 2 // 3, len(row)):
            if i < len(keys):
                known += 1
                supported += (q[row[i]] + keys[i]) % 83 < 30
            else:
                unknown += 1
    assert known == 131 and unknown == 217
    return {'with_trained_phase': known, 'supported_by_frozen_key': supported,
            'UNIDENTIFIED_K': unknown, 'total_suffix_cells': known + unknown}


def fit_full(raw, label):
    training = prefix(raw)
    fit = model.solve(training, 83, 30)
    if fit['status'] == 'SAT':
        check_witness(fit, training, 83, 30)
        fit['key_sha256'] = digest({'q': fit['q'], 'keystream': fit['keystream']})
        fit['suffix_diagnostic'] = suffix_diagnostic(raw, fit['q'], fit['keystream'])
    elif fit['status'] == 'UNSAT_UNVERIFIED':
        folder = HERE / 'artifacts'
        folder.mkdir(exist_ok=True)
        path = folder / (label + '.drup')
        assert not path.exists()
        path.write_bytes(('\n'.join(fit.pop('proof_lines')) + '\n').encode())
        fit['proof_path'] = str(path.relative_to(ROOT)).replace('\\', '/')
        fit['proof_sha256'] = file_hash(path)
        cnf_path = folder / (label + '.cnf')
        assert not cnf_path.exists()
        cnf_path.write_bytes(model.dimacs(model.build(training, 83, 30)).encode())
        fit['cnf_path'] = str(cnf_path.relative_to(ROOT)).replace('\\', '/')
    return fit


def main():
    output = ROOT / 'results/keystream_sat.json'
    assert not output.exists(), 'Preserve original evaluated report'
    corpus = load_corpus()
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    runtime = json.loads((ROOT / 'results/keystream_sat_runtime.json').read_text())
    assert runtime['records'][1]['mode'] == 'no-proof' and runtime['records'][1]['returncode'] == 0
    report = {'schema': 'eyes-keystream-global-sat-v1', 'seed': SEED,
              'coordinates': 'zero-based,header-inclusive,half-open', 'analysis_symbols_loaded': 1036,
              'training_symbols': 688, 'suffix_symbols': 348, 'cap': 30,
              'scope': 'Any shared83q/synchronousK/contiguousL<=30/allfirstsymbols;no panelphase/realignment.',
              'gates': gates(), 'full_plants': [], 'controls': [], 'language_fits': 0,
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in
                         (ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'model.py',
                          HERE / 'proof.py', HERE / 'certificate.py', HERE / 'runtime_check.py',
                          ROOT / 'results/keystream_sat_runtime.json',
                          HERE / 'check.py', HERE / 'test_engine.py', HERE / 'PROTOCOL.md')},
              'run_status': 'running', 'target_admitted': False}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    for i in range(8):
        q, keys, plain, raw = full_plant(i)
        canonical_q, canonical_k, reflected = model.normalize(q, keys, 83, 30)
        encoding = model.build(prefix(raw), 83, 30)
        model.true_assignment(encoding, canonical_q, canonical_k)
        fit = fit_full(raw, f'plant_{i}')
        entry = {'index': i, 'planted_q': q, 'planted_keystream': keys, 'normalized_q': canonical_q,
                 'planted_key_sha256': digest({'q': q, 'keystream': keys}),
                 'raw_sha256': digest(raw), 'plain_sha256': digest(plain), 'fit': fit,
                 'gauge_reflected': reflected, 'passed': fit['status'] == 'SAT'}
        if fit['status'] == 'SAT':
            entry['exact_normalized_planted_q'] = fit['q'] == canonical_q
        report['full_plants'].append(entry)
        save()
        print('full plant', i, fit['status'], 'conflicts=', fit['statistics']['conflicts'], flush=True)
        if fit['status'] == 'UNSAT_UNVERIFIED':
            report['run_status'] = 'DEFECT_KNOWN_SAT_UNSAT;no target/control fits'
            save()
            return
    if not all(x['passed'] for x in report['full_plants']):
        report['run_status'] = 'finished;capability gate incomplete;no target/control fits'
        save()
        print('Capability incomplete;no Noita/control fits', flush=True)
        return
    report['target_admitted'] = True
    report['target'] = fit_full(corpus, 'target')
    save()
    print('target', report['target']['status'], flush=True)
    for i in range(16):
        permutation = random.Random(SEED + 400 + i).sample(range(83), 83)
        raw = {name: [permutation[x] for x in row] for name, row in corpus.items()}
        fit = fit_full(raw, f'control_{i}')
        report['controls'].append({'index': i, 'raw_sha256': digest(raw),
                                   'permutation_sha256': digest(permutation), 'fit': fit})
        save()
        print('control', i, fit['status'], flush=True)
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
