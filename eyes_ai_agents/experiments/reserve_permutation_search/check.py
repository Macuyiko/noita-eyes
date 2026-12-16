"""N50 independent joint CNF, physical witness and process-lifecycle audit."""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_permutation import check as old

digest, sha, prefix, NAMES, LENGTHS = old.digest, old.sha, old.prefix, old.NAMES, old.LENGTHS


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N50|2026102850|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def context(raw, n, cap):
    spec = old.layout(n, max(len(row) for row in raw.values()) - 1, cap)
    streams = [old.tokens(raw, h, n) for h in range(n)]
    tops = [spec['variables'] + h + 1 for h in range(n)]
    extra = 1 + n * (n - 1) // 2 + 2 * n
    extra += sum(1 if r['status'] == 'REJECTED_TOP_ZERO' else len(r['observations']) for r in streams)
    return {'base': spec, 'n': n, 'cap': cap, 'tops': tops, 'streams': streams, 'variables': spec['variables'] + n,
            'clauses': spec['fixed_clauses'] + spec['counter_clauses'] + extra, 'raw_sha256': digest(raw)}


def clauses(ctx):
    spec, z = ctx['base'], ctx['tops']
    p, c, _ = old.ids(spec)
    yield from old.clauses(spec, [])
    yield z
    for a, b in itertools.combinations(z, 2):
        yield [-a, -b]
    for h, var in enumerate(z):
        yield [-var, p[h][h]]
        yield [-var, -c[0][h]]
    for h, info in enumerate(ctx['streams']):
        if info['status'] == 'REJECTED_TOP_ZERO':
            yield [-z[h]]
        else:
            for t, b in info['observations']:
                yield [-z[h], c[t][info['labels'][b]]]


def assignment(ctx, key):
    H, labels = key['top'], key['labels']
    rawF = list(range(ctx['n']))
    for i, card in enumerate(labels):
        rawF[card] = labels[key['F'][i]]
    active = [labels[i] for i in key['A']]
    value = old.assignment(ctx['base'], rawF, active) + [False] * ctx['n']
    value[ctx['tops'][H]] = True
    return value


def cnf_summary(ctx, value=None):
    head = f'p cnf {ctx["variables"]} {ctx["clauses"]}\n'.encode()
    h, size, count, literals, bad = hashlib.sha256(head), len(head), 0, 0, 0
    for row in clauses(ctx):
        line = (' '.join(str(v) for v in row) + ' 0\n').encode()
        h.update(line)
        size += len(line)
        count += 1
        literals += len(row)
        if value is not None:
            bad += not any(value[abs(v)] == (v > 0) for v in row)
    assert count == ctx['clauses']
    return {'variables': ctx['variables'], 'clauses': count, 'literals': literals, 'bytes': size,
            'sha256': h.hexdigest(), 'violated_clauses': bad if value is not None else None}


def validate_model(raw, n, cap, model, stored_cnf):
    ctx = context(raw, n, cap)
    assert len(model) == ctx['variables'] and {abs(v) for v in model} == set(range(1, ctx['variables'] + 1))
    value = [False] * (ctx['variables'] + 1)
    for v in model:
        value[abs(v)] = v > 0
    summary = cnf_summary(ctx, value)
    assert summary['violated_clauses'] == 0
    assert {k: v for k, v in summary.items() if k != 'violated_clauses'} == {k: v for k, v in stored_cnf.items() if k != 'violated_clauses'}
    p, c, _ = old.ids(ctx['base'])
    tops = [h for h, var in enumerate(ctx['tops']) if value[var]]
    assert len(tops) == 1
    H = tops[0]
    assert all(sum(value[v] for v in row) == 1 for row in p)
    F = [next(j for j, var in enumerate(row) if value[var]) for row in p]
    active = [b for b, var in enumerate(c[0]) if value[var]]
    assert sorted(F) == list(range(n)) and F[H] == H and H not in active and len(active) <= cap
    labels = [b for b in range(n) if b != H]
    key = {'top': H, 'labels': labels, 'F': [labels.index(F[b]) for b in labels], 'A': [labels.index(b) for b in active]}
    assert assignment(ctx, key) == value
    can = old.canonical(key)
    support, codes = old.physical_support(raw, can['initial'], can['R'])
    assert support is not None and set(support) <= set(can['selectors'])
    assert {name: old.physical(row, can['initial'], can['R']) for name, row in codes.items()} == raw
    return key


def read_ref(ref):
    assert sha(ROOT / ref['path']) == ref['sha256'], ref['path']
    return (ROOT / ref['path']).read_bytes()


def dependencies(info):
    assert info['solver'] == 'Minisat22' and info['python_sat_version'] == '1.9.dev17'
    for name in ('pysat', 'native'):
        assert sha(info[name + '_path']) == info[name + '_sha256']
    assert sha(info['executable']) == info['executable_sha256']


def audit_process(record, job, seconds):
    assert record['deadline_seconds'] == seconds
    assert record['policy'] == 'Popen.communicate(timeout)->kill->communicate/reap'
    actual_job = json.loads(read_ref(record['input']))
    assert actual_job == job
    assert sha(ROOT / 'experiments/reserve_permutation_search/worker.py') == record['worker_source_sha256']
    assert sha(ROOT / 'experiments/reserve_permutation_search/process.py') == record['parent_source_sha256']
    saved = json.loads(read_ref(record['result_reference']))
    assert saved == {k: v for k, v in record.items() if k != 'result_reference'}
    stdout = read_ref(record['stdout'])
    read_ref(record['stderr'])
    events = []
    if record['marker'] is not None:
        content = read_ref(record['marker'])
        for line in content.splitlines(keepends=True):
            if line.endswith(b'\n'):
                events.append(json.loads(line))
        assert all(e['job_sha256'] == record['input']['sha256'] for e in events)
        assert [e['monotonic_ns'] for e in events] == sorted(e['monotonic_ns'] for e in events)
        for e in events:
            if 'dependencies' in e:
                dependencies(e['dependencies'])
    if seconds == 0:
        assert not record['launched'] and record['pid'] is None and record['worker'] is None
        assert not record['deadline_event'] and not record['kill_requested'] and not record['reaped']
        assert record['status'] == 'UNKNOWN_NO_RUN' and record['native_statistics'] is None and not events
        return events
    assert record['launched'] and record['pid'] is not None and record['reaped']
    assert record['end_monotonic_ns'] >= record['start_monotonic_ns']
    assert record['elapsed_seconds'] >= 0 and record['overshoot_seconds'] == max(0., record['elapsed_seconds'] - seconds)
    if record['deadline_event']:
        assert record['kill_requested'] and record['returncode'] != 0 and record['status'] == 'UNKNOWN_TIMEOUT'
        assert record['worker'] is None and record['native_statistics'] is None
        assert record['kill_reap_seconds'] >= 0 and record['elapsed_seconds'] >= seconds
        assert record['start_monotonic_ns'] <= record['kill_monotonic_ns'] <= record['end_monotonic_ns']
    else:
        assert not record['kill_requested'] and record['kill_reap_seconds'] is None
        if record['returncode'] == 0 and record['worker'] is not None:
            worker = json.loads(stdout)
            assert worker == record['worker'] and worker['job_sha256'] == record['input']['sha256']
            assert worker['status'] == record['status'] and record['native_statistics'] == worker.get('statistics')
            dependencies(worker['dependencies'])
            assert events[-1]['phase'] == 'COMPLETED'
        else:
            assert record['status'] == 'INVALID_RUNTIME'
    return events


def boolean_cases():
    result = []
    for i in range(64):
        rng, clauses = random.Random(seed('boolean', i)), []
        for _ in range(12):
            row = rng.sample(range(1, 7), 3)
            clauses.append([v * rng.choice((-1, 1)) for v in row])
        result.append(clauses)
    return result


def tiny_inputs():
    rng, result = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            plant = old.sample('tiny', i, 5, 2, {str(j): 12 for j in range(3)}, rng)
            raw = plant['raw']
        else:
            plant, raw = None, {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        result.append({'index': i, 'raw': raw, 'truth': plant})
    return result


def tiny_exists(raw):
    found = False
    for H in range(5):
        info = old.tokens(raw, H, 5)
        if info['status'] != 'TOKENS':
            continue
        for F in itertools.permutations(range(4)):
            needed = old.required(info, F)
            if len(needed) <= 2:
                key = {'top': H, 'labels': info['labels'], 'F': list(F), 'A': needed}
                can = old.canonical(key)
                support, codes = old.physical_support(raw, can['initial'], can['R'])
                assert set(support) <= set(can['selectors'])
                assert {name: old.physical(row, can['initial'], can['R']) for name, row in codes.items()} == raw
                found = True
    return found


def plant(i):
    rng = random.Random(seed('plant', i))
    initial = rng.sample(range(83), 83)
    R = [0] + rng.sample(range(1, 83), 82)
    visited, cycles = {0}, []
    for start in range(1, 83):
        if start in visited:
            continue
        row, p = [], start
        while p not in visited:
            row.append(p)
            visited.add(p)
            p = R[p]
        cycles.append(row)
    if len(cycles) > 26:
        return {'index': i, 'initial': initial, 'R': R, 'cycles': cycles, 'status': 'UNKNOWN_UNAVAILABLE_PLANT'}
    active = [rng.choice(cycle) for cycle in cycles]
    active += rng.sample([p for p in range(1, 83) if p not in active], 26 - len(active))
    codes = {name: [rng.choice(active) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
    raw = {name: old.physical(row, initial, R) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'R': R, 'cycles': cycles, 'selectors': active, 'codes': codes,
            'raw': raw, 'status': 'AVAILABLE'}


def evaluate(raw, key):
    frozen = digest(key)
    can = old.canonical(key)
    support, codes = old.physical_support(raw, can['initial'], can['R'])
    hits, total, prefix_errors = 0, 0, 0
    for name, row in codes.items():
        cut = 2 * len(row) // 3
        prefix_errors += sum(h not in can['selectors'] for h in row[:cut])
        hits += sum(h in can['selectors'] for h in row[cut:])
        total += len(row) - cut
    assert {name: old.physical(row, can['initial'], can['R']) for name, row in codes.items()} == raw
    return {'frozen_before_suffix_key_sha256': frozen, 'prefix_errors': prefix_errors, 'suffix_hits': hits,
            'suffix_total': total, 'suffix_membership': hits / total, 'full_selector_sequence': codes,
            'full_used_selector_support': support, 'active_selector_support': can['selectors']}


def diagnose(p, key, evaluation):
    true = old.conjugate(p['initial'], p['R'], p['selectors'])
    correct_top = key['top'] == true['top']
    exactF, exactA = correct_top and key['F'] == true['F'], correct_top and key['A'] == true['A']
    return {'correct_top': correct_top, 'exact_F': exactF, 'exact_A': exactA,
            'full_recovery_gate_passed': correct_top and exactF and exactA and evaluation['prefix_errors'] == 0 and evaluation['suffix_membership'] >= .9}


def prior_keys():
    value = old.prior_keys()
    report = json.loads((ROOT / 'results/reserve_permutation.json').read_text())
    for item in report['key_exposure']:
        value.setdefault(item['pair_sha256'], []).append(['reserve_permutation', item['index']])
    return value


def prerequisite():
    expected = {'reserve_permutation.json': '5a6dc8b3678fd1c4b3515dab59e8553e638a9f3d94c8cc531fc0e0597974d5d9',
                'reserve_permutation_audit.json': 'd8dc34d71952db3fad9570ee7d7b1547e5d3e32049f3ac824c0e46c8efe17ead'}
    for name, value in expected.items():
        assert sha(ROOT / 'results' / name) == value
    report = json.loads((ROOT / 'results/reserve_permutation.json').read_text())
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    audit = json.loads((ROOT / 'results/reserve_permutation_audit.json').read_text())
    assert audit['report_sha256'] == expected['reserve_permutation.json'] and audit['full_supplied_keys'] == 16
    return expected


def code_hashes():
    value = old.code_hashes()
    here = ROOT / 'experiments/reserve_permutation_search'
    value.update({str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in list(here.glob('*.py')) + [here / 'PROTOCOL.md', here / 'FIXTURES.md']})
    for name in ('reserve_permutation.json', 'reserve_permutation_audit.json'):
        value['results/' + name] = sha(ROOT / 'results' / name)
    return value


def negative_fixtures():
    raw = {'fixture': [1, 2]}
    ctx = context(raw, 3, 2)
    key = {'top': 0, 'labels': [1, 2], 'F': [0, 1], 'A': [0, 1]}
    good = assignment(ctx, key)
    cnf = list(clauses(ctx))
    assert all(any(good[abs(v)] == (v > 0) for v in row) for row in cnf)
    p, c, d = old.ids(ctx['base'])
    result = []
    for kind in ('duplicate_top', 'active_dummy', 'nonfixed_dummy', 'invalid_reserve_permutation', 'counter'):
        bad = list(good)
        if kind == 'duplicate_top':
            bad[ctx['tops'][1]] = True
        elif kind == 'active_dummy':
            bad[c[0][0]] = True
        elif kind == 'nonfixed_dummy':
            for var in (p[0][0], p[1][1]):
                bad[var] = False
            for var in (p[0][1], p[1][0]):
                bad[var] = True
        elif kind == 'invalid_reserve_permutation':
            bad[p[1][1]] = False
        else:
            bad[d[2][1]] = not bad[d[2][1]]
        assert not all(any(bad[abs(v)] == (v > 0) for v in row) for row in cnf)
        result.append({'kind': kind, 'assignment_sha256': digest(bad)})
    empty_key = {**key, 'A': []}
    empty = assignment(ctx, empty_key)
    conditional_start = ctx['base']['fixed_clauses'] + ctx['base']['counter_clauses'] + 1 + 3 + 6
    assert all(any(empty[abs(v)] == (v > 0) for v in row) for row in cnf[:conditional_start])
    assert not all(any(empty[abs(v)] == (v > 0) for v in row) for row in cnf)
    result.append({'kind': 'missing_conditional_occurrence', 'assignment_sha256': digest(empty)})
    can = old.canonical(empty_key)
    support, _ = old.physical_support(raw, can['initial'], can['R'])
    assert not set(support) <= set(can['selectors'])
    result.append({'kind': 'physical_replay', 'key_sha256': digest(can)})
    return result


def runtime_gate(records):
    assert set(records) == {'zero', 'spin_1', 'spin_7', 'php_1', 'php_7', 'boolean'}
    audit_process(records['zero'], {'kind': 'spin'}, 0)
    good = records['zero']['status'] == 'UNKNOWN_NO_RUN'
    for seconds in (1, 7):
        r = records[f'spin_{seconds}']
        events = audit_process(r, {'kind': 'spin'}, seconds)
        good &= r['status'] == 'UNKNOWN_TIMEOUT' and any(e['phase'] == 'CPU_SPIN' for e in events)
    native_timeouts = 0
    for seconds in (1, 7):
        r = records[f'php_{seconds}']
        events = audit_process(r, {'kind': 'php'}, seconds)
        phases = [e['phase'] for e in events]
        native_timeouts += r['status'] == 'UNKNOWN_TIMEOUT' and 'SOLVE_ENTER' in phases and 'SOLVE_EXIT' not in phases
        good &= r['status'] in ('UNKNOWN_TIMEOUT', 'UNSAT_UNVERIFIED')
    good &= native_timeouts >= 1
    data = boolean_cases()
    r = records['boolean']
    audit_process(r, {'kind': 'boolean_batch', 'cnfs': data}, 7)
    if r['status'] != 'FINISHED_BATCH':
        return False
    worker = r['worker']
    assert worker['native_calls'] == 64 and len(worker['answers']) == 64
    for cnf, answer in zip(data, worker['answers']):
        exists = any(all(any((mask & (1 << (abs(v) - 1)) != 0) == (v > 0) for v in row) for row in cnf) for mask in range(64))
        good &= answer['sat'] == exists
        if answer['sat']:
            model = {abs(v): v > 0 for v in answer['model']}
            good &= all(any(model[abs(v)] == (v > 0) for v in row) for row in cnf)
        else:
            good &= answer['model'] is None
    return bool(good)


def audit_preflight(report):
    assert report['schema'] == 'eyes-reserve-permutation-search-preflight-v1'
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert report['prerequisite'] == prerequisite()
    passed = runtime_gate(report['runtime'])
    assert report['runtime_gate_passed'] == passed
    tiny_pass = False
    if not passed:
        assert report['tiny'] == [] and report['negative_fixtures'] is None
    else:
        cases = tiny_inputs()
        assert len(report['tiny']) == 64
        tiny_pass = True
        for i, (case, entry) in enumerate(zip(cases, report['tiny'])):
            raw = case['raw']
            assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
            ctx = context(raw, 5, 2)
            assert entry['expected_cnf'] == cnf_summary(ctx)
            if case['truth'] is not None:
                p = case['truth']
                key = old.conjugate(p['initial'], p['R'], p['selectors'])
                profile = cnf_summary(ctx, assignment(ctx, key))
                assert profile['violated_clauses'] == 0 and entry['true_assignment_cnf'] == profile
            else:
                assert entry['true_assignment_cnf'] is None
            exists = tiny_exists(raw)
            assert entry['oracle'] == exists
            record = entry['worker']
            audit_process(record, {'kind': 'joint', 'raw': raw, 'n': 5, 'cap': 2}, 7)
            valid = False
            if record['status'] == 'SAT':
                try:
                    key = validate_model(raw, 5, 2, record['worker']['model'], record['worker']['cnf'])
                    valid = exists and entry['key'] == key and entry['key_sha256'] == digest(key)
                except AssertionError:
                    assert not entry['validation_passed']
            elif record['status'] == 'UNSAT_UNVERIFIED':
                valid = not exists
                assert entry['key'] is None and entry['key_sha256'] is None
            else:
                assert entry['key'] is None
            assert entry['validation_passed'] == valid
            tiny_pass &= valid
        assert report['negative_fixtures'] == negative_fixtures()
    assert report['tiny_gate_passed'] == bool(tiny_pass)
    assert report['preflight_gate_passed'] == (passed and tiny_pass)
    assert report['target_fits'] == report['control_fits'] == 0
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == report['analysis_symbols_loaded'] == 1036
    assert report['control_hashes'] == [digest(raw) for raw in old.old.raw_controls(corpus)]
    return {'runtime_gate_passed': passed, 'tiny_gate_passed': bool(tiny_pass), 'tiny_cases': len(report['tiny']),
            'negative_fixtures': 0 if report['negative_fixtures'] is None else len(report['negative_fixtures']),
            'target_fits': 0, 'control_fits': 0}


def exposure_records(plants):
    pairs, seen_pair, seen_physical, seen_member = prior_keys(), set(), set(), set()
    previous = json.loads((ROOT / 'results/reserve_permutation.json').read_text())['full_plants']
    physical = {p['physical_key_sha256']: p['index'] for p in previous}
    membership = {p['membership_key_sha256']: p['index'] for p in previous}
    result = []
    for p in plants:
        if p['status'] != 'AVAILABLE':
            result.append({'index': p['index'], 'status': p['status']})
            continue
        pair = digest({'initial': p['initial'], 'selectors': p['selectors']})
        pk = digest({k: p[k] for k in ('initial', 'R', 'selectors')})
        mk = digest(old.conjugate(p['initial'], p['R'], p['selectors']))
        cycle_type = sorted(len(c) for c in p['cycles'])
        # N41/42/44/45:82cycle; N46/47:41+41; N48:1+81. Their exact
        # normalized hashes cannot match a different cycle type. If a new
        # key lands in one of those types, retain UNKNOWN rather than claim
        # an unavailable normalized-key comparison was performed.
        old_type_overlap = cycle_type in ([82], [41, 41], [1, 81])
        exposed = pair in pairs or pair in seen_pair or pk in physical or pk in seen_physical or mk in membership or mk in seen_member
        status = 'UNKNOWN_EXPOSED_KEY' if exposed else 'UNKNOWN_EXPOSURE_FORMAT' if old_type_overlap else 'UNEXPOSED_CHECKED_FORMATS'
        result.append({'index': p['index'], 'status': status, 'pair_sha256': pair, 'physical_key_sha256': pk,
                       'membership_key_sha256': mk, 'prior_pair_matches': pairs.get(pair, []),
                       'prior_N49_physical_match': physical.get(pk), 'prior_N49_membership_match': membership.get(mk),
                       'duplicate_pair': pair in seen_pair, 'duplicate_physical': pk in seen_physical,
                       'duplicate_membership': mk in seen_member, 'cycle_type': cycle_type,
                       'older_fixed_family_type_overlap': old_type_overlap})
        seen_pair.add(pair)
        seen_physical.add(pk)
        seen_member.add(mk)
    return result


def audit_fit(raw, entry, name):
    assert entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(prefix(raw))
    r = entry['worker']
    assert r['name'] == name
    audit_process(r, {'kind': 'joint', 'raw': prefix(raw), 'n': 83, 'cap': 26}, 120)
    assert entry['status'] == r['status']
    if r['status'] == 'SAT':
        key = validate_model(prefix(raw), 83, 26, r['worker']['model'], r['worker']['cnf'])
        assert entry['key'] == key and entry['key_sha256'] == digest(key)
        assert entry['evaluation'] == evaluate(raw, key)
    else:
        assert entry['key'] is None and entry['key_sha256'] is None and entry['evaluation'] is None


def verify_calibration(report):
    plants = [plant(i) for i in range(8)]
    records = exposure_records(plants)
    assert report['key_exposure'] == records and len(report['plant_inputs']) == len(report['calibration']) == 8
    passed = True
    for i, (p, exposure, meta, entry) in enumerate(zip(plants, records, report['plant_inputs'], report['calibration'])):
        assert meta['index'] == entry['index'] == i and meta['plant_sha256'] == digest(p)
        if p['status'] != 'AVAILABLE':
            assert entry['status'] == p['status'] and entry.get('fit') is None
            passed = False
            continue
        true = old.conjugate(p['initial'], p['R'], p['selectors'])
        assert meta['true_key_sha256'] == digest(true)
        ctx = context(prefix(p['raw']), 83, 26)
        assert meta['true_assignment_cnf'] == cnf_summary(ctx, assignment(ctx, true))
        assert meta['true_assignment_cnf']['violated_clauses'] == 0
        assert {name: old.physical(row, p['initial'], p['R']) for name, row in p['codes'].items()} == p['raw']
        coverage = len({c for row in prefix(p['raw']).values() for c in row})
        assert meta['prefix_raw_coverage'] == coverage
        if exposure['status'] != 'UNEXPOSED_CHECKED_FORMATS':
            assert entry['status'] == exposure['status'] and entry.get('fit') is None
            passed = False
        elif coverage != 83:
            assert entry['status'] == 'UNKNOWN_COVERAGE' and entry.get('fit') is None
            passed = False
        else:
            fit = entry['fit']
            audit_fit(p['raw'], fit, f'plant_{i}')
            assert entry['status'] == fit['status']
            expected = diagnose(p, fit['key'], fit['evaluation']) if fit['key'] is not None else {'full_recovery_gate_passed': False}
            assert entry['diagnosis'] == expected
            passed &= expected['full_recovery_gate_passed']
    assert report['calibration_gate_passed'] == bool(passed)
    return bool(passed)


def main():
    path = ROOT / 'results/reserve_permutation_search.json'
    output = ROOT / 'results/reserve_permutation_search_audit.json'
    assert not output.exists(), 'Preserve original N50 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-reserve-permutation-search-v1' and report['run_status'].startswith('finished;')
    for relative, value in report['hashes'].items():
        assert sha(ROOT / relative) == value, relative
    assert report['prerequisite'] == prerequisite()
    preflight = json.loads((ROOT / 'results/reserve_permutation_search_preflight.json').read_text())
    gates = audit_preflight(preflight)
    assert report['preflight_gate_passed'] == preflight['preflight_gate_passed']
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open' and report['analysis_symbols_loaded'] == 1036
    assert report['training_cells'] == 688 and report['suffix_cells'] == 348 and report['letter_fits'] == 0
    jobs = []
    if not report['preflight_gate_passed']:
        assert report['plant_inputs'] == report['calibration'] == report['key_exposure'] == []
        assert report['calibration_gate_passed'] is None and not report['calibration_verified_before_target']
        assert report['target'] is None and report['controls'] == [] and report['target_fits'] == 0
    else:
        calibrated = verify_calibration(report)
        jobs += [e['fit']['worker'] for e in report['calibration'] if e.get('fit') is not None]
        if not calibrated:
            assert report['target'] is None and report['controls'] == [] and report['target_fits'] == 0
            assert not report['calibration_verified_before_target']
        else:
            assert report['calibration_verified_before_target'] and report['target_fits'] == 1
            corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
            audit_fit(corpus, report['target'], 'target')
            jobs.append(report['target']['worker'])
            assert len(report['controls']) == 16
            for i, (raw, entry) in enumerate(zip(old.old.raw_controls(corpus), report['controls'])):
                assert entry['index'] == i
                audit_fit(raw, entry['fit'], f'control_{i}')
                jobs.append(entry['fit']['worker'])
    assert report['full_worker_jobs'] == len(jobs) <= 25
    assert report['requested_worker_seconds'] == 120 * len(jobs) <= 3000
    audit = {'schema': 'eyes-reserve-permutation-search-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'preflight': gates,
             'calibration_gate_passed': report['calibration_gate_passed'],
             'calibration_statuses': [e['status'] for e in report['calibration']],
             'full_worker_jobs': len(jobs), 'timeouts': sum(r['status'] == 'UNKNOWN_TIMEOUT' for r in jobs),
             'requested_worker_seconds': 120 * len(jobs), 'target_fits': report['target_fits'],
             'scope': 'Mechanicalrecovery/runtimeaudit;UNSATunverified/timeoutsnotexclusions;notplaintextorhistoricalmeaning.'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N50 independent joint-CNF/physical/source/process-deadline/admission audit')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
