"""N42 independent admissions, lossless traces, all-top selection and replay.

Imports the audited N41 checker only; no wrapper/fitter/Hungarian code.
"""
import base64
import hashlib
import itertools
import json
import random
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.reserve_assignment import check as old

SEED = 2026102842
NAMES, LENGTHS = old.NAMES, old.LENGTHS
sha, digest = old.sha, old.digest


def unpack(record):
    assert set(record) == {'encoding', 'json_bytes', 'compressed_bytes', 'json_sha256', 'compressed_sha256', 'data'}
    assert record['encoding'] == 'canonical-json+zlib9+base64'
    compressed = base64.b64decode(record['data'], validate=True)
    assert len(compressed) == record['compressed_bytes']
    assert hashlib.sha256(compressed).hexdigest() == record['compressed_sha256']
    raw = zlib.decompress(compressed)
    assert len(raw) == record['json_bytes']
    assert hashlib.sha256(raw).hexdigest() == record['json_sha256']
    result = json.loads(raw)
    assert json.dumps(result, sort_keys=True, separators=(',', ':')).encode() == raw
    return result


def admission(raw, H, n, cap):
    for name, row in raw.items():
        if row and row[0] == H:
            return {'top': H, 'status': 'REJECTED_TOP_ZERO', 'witness': {'panel': name, 'position': 0, 'card': H}}
    labels, streams, times, anchor, locked = old.occurrences(raw, H, n)
    if len(locked) > cap:
        support = []
        for name, events in streams.items():
            for t, (b, residue) in enumerate(events):
                if b == anchor:
                    assert residue == t % (n - 1)
                    support.append({'panel': name, 'position': t, 'residue': residue})
        assert sorted({e['residue'] for e in support}) == locked
        return {'top': H, 'status': 'REJECTED_TOP_ANCHOR_BOUND', 'anchor': labels[anchor],
                'locked': locked, 'supporting_occurrences': support}
    return {'top': H, 'status': 'ADMITTED', 'anchor': labels[anchor], 'locked': locked,
            'unobserved_tokens': [labels[b] for b in range(n - 1) if not times[b]]}


def replay(raw, wrapper):
    n, cap = wrapper['n'], wrapper['cap']
    assert len(wrapper['branches']) == wrapper['visited_tops'] <= n
    selected, assignments, restarts, zero_tops, best_errors = None, 0, 0, [], []
    for H, entry in enumerate(wrapper['branches']):
        expected = admission(raw, H, n, cap)
        if expected['status'] == 'ADMITTED':
            assert entry['status'] == 'FITTED'
            assert set(entry) == set(expected) | {'trace', 'best'}
            compared = dict(entry)
            compared.pop('trace')
            compared.pop('best')
            compared['status'] = 'ADMITTED'
            assert compared == expected
            fit = unpack(entry['trace'])
            assert fit['status'] == 'FINISHED' and fit['seed'] == wrapper['seed'] + 100000 * H
            assert fit['requested_restarts'] == wrapper['requested_restarts_per_top']
            assert fit['requested_iterations'] == wrapper['requested_iterations_per_restart']
            assert entry['best'] == fit['best']
            assignments += old.replay(raw, H, fit, n, cap)
            restarts += len(fit['restarts'])
            candidate = {'top': H, 'anchor': fit['anchor'], 'labels': fit['labels'], **fit['best']}
            if selected is None or candidate['error'] < selected['error']:
                selected = candidate
            best_errors.append([H, candidate['error']])
            if candidate['error'] == 0:
                zero_tops.append(H)
        else:
            assert entry == expected
    assert wrapper['selected'] == selected and wrapper['global_assignments'] == assignments
    assert wrapper['restarts'] == restarts and wrapper['zero_error_tops'] == zero_tops
    assert wrapper['branch_best_errors'] == best_errors
    expected_status = 'UNKNOWN_SAFETY_LIMIT' if len(wrapper['branches']) < n else 'FINISHED' if selected else 'NO_CANDIDATE_UNKNOWN'
    assert wrapper['status'] == expected_status
    assert wrapper['wall_seconds'] >= 0
    return assignments


def oracle(raw, n=5, cap=2):
    """Complete tiny reserve-permutation/mask oracle, never a full-size fit."""
    output = []
    for H in range(n):
        admitted = admission(raw, H, n, cap)
        if admitted['status'] != 'ADMITTED':
            output.append({'top': H, 'minimum': None, 'status': admitted['status']})
            continue
        _, streams, _, anchor, locked = old.occurrences(raw, H, n)
        minimum = None
        for q in itertools.permutations(range(n - 1)):
            if q[anchor] != 0:
                continue
            for U in itertools.combinations(range(n - 1), cap):
                if not set(locked).issubset(U):
                    continue
                errors = sum((q[b] + t) % (n - 1) not in U for events in streams.values() for b, t in events)
                minimum = errors if minimum is None else min(minimum, errors)
        assert minimum is not None
        output.append({'top': H, 'minimum': minimum, 'status': 'ORACLE_COMPLETE'})
    return output


def tiny_inputs():
    rng = random.Random(SEED + 20000)
    result = []
    for i in range(64):
        if i < 32:
            initial = rng.sample(range(5), 5)
            active = rng.sample(range(1, 5), 2)
            selectors = {str(j): [rng.choice(active) for _ in range(12)] for j in range(3)}
            raw = {name: old.physical(row, initial) for name, row in selectors.items()}
        else:
            raw = {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        result.append(raw)
    return result


def renaming_gate(raw):
    """All-top token-row equivariance, not optimizer trajectory equivariance."""
    records = []
    for i in range(16):
        rename = random.Random(SEED + 25000 + i).sample(range(5), 5)
        renamed = {name: [rename[c] for c in row] for name, row in raw.items()}
        for H in range(5):
            a, b = admission(raw, H, 5, 2), admission(renamed, rename[H], 5, 2)
            assert a['status'] == b['status']
            if a['status'] == 'REJECTED_TOP_ZERO':
                assert a['witness']['panel'] == b['witness']['panel']
            else:
                la, sa, ta, _, _ = old.occurrences(raw, H, 5)
                lb, sb, tb, _, _ = old.occurrences(renamed, rename[H], 5)
                for ca, cb in zip(la, [rename[c] for c in la]):
                    assert ta[la.index(ca)] == tb[lb.index(cb)]
                for name in raw:
                    assert [(rename[la[row]], t) for row, t in sa[name]] == [(lb[row], t) for row, t in sb[name]]
                assert max(map(lambda row: len(set(row)), ta)) == max(map(lambda row: len(set(row)), tb))
        records.append([i, digest(renamed)])
    return {'renamings': 16, 'top_tables_checked': 80, 'records_sha256': digest(records)}


def make_plant(index, values):
    offset = 212000 + 1200 * index
    passage = values[offset:offset + 1036]
    if len(passage) != 1036:
        return {'index': index, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT', 'available_cells': len(passage)}
    rng = random.Random(SEED + 100 + index)
    initial = rng.sample(range(83), 83)
    selectors = rng.sample(range(1, 83), 26)
    plain, raw, at = {}, {}, 0
    for name, length in zip(NAMES, LENGTHS):
        plain[name] = passage[at:at + length]
        raw[name] = old.physical([selectors[c] for c in plain[name]], initial)
        at += length
    return {'index': index, 'offset': offset, 'status': 'AVAILABLE', 'initial': initial,
            'selectors': selectors, 'plain': plain, 'raw': raw}


def invariances(p):
    records = []
    for i in range(16):
        rename = random.Random(SEED + 30000 + 100 * p['index'] + i).sample(range(83), 83)
        initial = [rename[c] for c in p['initial']]
        raw = {name: [rename[c] for c in row] for name, row in p['raw'].items()}
        coded = {name: old.physical_decode(row, initial) for name, row in raw.items()}
        assert coded == {name: [p['selectors'][c] for c in row] for name, row in p['plain'].items()}
        inverse = [rename.index(c) for c in range(83)]
        assert {name: [inverse[c] for c in row] for name, row in raw.items()} == p['raw']
        records.append([i, digest(raw), digest(initial), digest(coded)])
    return {'count': 16, 'records_sha256': digest(records)}


def diagnosis(p, wrapper):
    initial, raw, selected = p['initial'], p['raw'], wrapper['selected']
    trueH, selectedH = initial[0], selected['top']
    training = {name: row[:2 * len(row) // 3] for name, row in raw.items()}
    labels, _, _, anchor, _ = old.occurrences(training, trueH, 83)
    origin = initial.index(labels[anchor]) - 1
    true_q = [(initial.index(c) - 1 - origin) % 82 for c in labels]
    true_mask = sorted((h - 1 - origin) % 82 for h in p['selectors'])
    correct_top = selectedH == trueH
    result = {'true_top': trueH, 'selected_top': selectedH, 'correct_top': correct_top,
              'q_agreement_of82_if_correct_top': sum(a == b for a, b in zip(selected['q'], true_q)) if correct_top else None,
              'exact_full_key': correct_top and selected['q'] == true_q,
              'true_q_sha256': digest(true_q), 'selected_q_sha256': digest(selected['q']),
              'true_mask': true_mask, 'zero_error_tops': wrapper['zero_error_tops'],
              'true_branch_best_error': next((error for H, error in wrapper['branch_best_errors'] if H == trueH), None)}
    for tag, H, q, U in (('selected', selectedH, selected['q'], selected['mask']), ('truth', trueH, true_q, true_mask)):
        _, streams, _, _, _ = old.occurrences(raw, H, 83)
        prefix_hist, suffix_hist = [0] * 82, [0] * 82
        for name, events in streams.items():
            for t, (b, residue) in enumerate(events):
                hist = prefix_hist if t < len(training[name]) else suffix_hist
                hist[(q[b] + residue) % 82] += 1
        hits = sum(suffix_hist[p] for p in U)
        result[tag] = {'training_histogram': prefix_hist, 'suffix_histogram': suffix_hist,
                       'training_support': sum(c > 0 for c in prefix_hist),
                       'training_errors': sum(c for p, c in enumerate(prefix_hist) if p not in U),
                       'suffix_hits': hits, 'suffix_total': sum(suffix_hist), 'suffix_membership': hits / sum(suffix_hist),
                       'mask_residues_unobserved_in_training': [p for p in U if not prefix_hist[p]],
                       'suffix_hits_in_unobserved_mask_residues': sum(suffix_hist[p] for p in U if not prefix_hist[p])}
    assert result['selected']['training_errors'] == selected['error']
    result['full_recovery_gate_passed'] = wrapper['status'] == 'FINISHED' and result['exact_full_key'] and selected['error'] == 0 and 10 * result['selected']['suffix_hits'] >= 9 * result['selected']['suffix_total']
    return result


def audit_preflight(report):
    assert report['schema'] == 'eyes-unknown-top-preflight-v1' and report['seed'] == SEED
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    gates, data = report['gates'], tiny_inputs()
    assert len(gates['tiny']) == 64
    misses, codec_records, trace_examples = [], [], []
    assignments = oracle_zero_cases = 0
    for i, (raw, entry) in enumerate(zip(data, gates['tiny'])):
        assert entry['index'] == i and entry['raw_sha256'] == digest(raw)
        expected = oracle(raw)
        assert entry['oracle'] == expected
        fitted = entry['wrapper']
        assert fitted['seed'] == SEED + 21000 + i and fitted['n'] == 5 and fitted['cap'] == 2
        assert fitted['requested_restarts_per_top'] == 3 and fitted['requested_iterations_per_restart'] == 7
        assignments += replay(raw, fitted)
        zero_tops = [b['top'] for b in expected if b['minimum'] == 0]
        oracle_zero_cases += bool(zero_tops)
        passed = not zero_tops or (fitted['selected'] is not None and fitted['selected']['error'] == 0)
        assert entry['zero_recovery_passed'] == passed
        if not passed:
            misses.append(i)
        if fitted['selected'] is not None and fitted['selected']['error'] == 0:
            assert fitted['selected']['top'] in zero_tops
        for branch in fitted['branches']:
            if branch['status'] == 'FITTED' and len(codec_records) < 8:
                trace = branch['trace']
                unpack(trace)
                codec_records.append({'json_sha256': trace['json_sha256'], 'compressed_sha256': trace['compressed_sha256']})
                trace_examples.append(trace)
    assert gates['oracle_zero_misses'] == misses and gates['capability_gate_passed'] == (not misses)
    assert gates['codec'] == {'roundtrips': 8, 'corruption_negatives': 16, 'records': codec_records}
    assert len(trace_examples) == 8
    for trace in trace_examples:
        for bad_kind in ('byte', 'json_digest'):
            bad = dict(trace)
            if bad_kind == 'byte':
                compressed = bytearray(base64.b64decode(trace['data']))
                compressed[len(compressed) // 2] ^= 1
                bad['data'] = base64.b64encode(compressed).decode()
            else:
                bad['json_sha256'] = '0' * 64
            try:
                unpack(bad)
            except (AssertionError, ValueError):
                pass
            else:
                raise AssertionError('corrupt trace admitted')
    rng = random.Random(SEED + 26000)
    negative_raw = {}
    for j in range(3):
        row = [rng.randrange(1, 5)]
        for _ in range(23):
            row.append(rng.choice([c for c in range(5) if c != row[-1]]))
        negative_raw[str(j)] = row
    negatives = gates['negatives']
    assert negatives['anchor_raw'] == negative_raw
    assert negatives['anchor_rejection'] == admission(negative_raw, 0, 5, 2)
    assert negatives['anchor_rejection']['status'] == 'REJECTED_TOP_ANCHOR_BOUND'
    assert negatives['zero_raw'] == {'0': [0, 1, 2]}
    assert negatives['zero_rejection'] == admission(negatives['zero_raw'], 0, 5, 2)
    assert negatives['zero_rejection']['status'] == 'REJECTED_TOP_ZERO'
    for field, expected_assignments in (('budget', None), ('deadline', 0)):
        fitted = gates[field]
        assert fitted['seed'] == SEED + 24000 and fitted['n'] == 5 and fitted['cap'] == 2
        assert fitted['requested_restarts_per_top'] == 3 and fitted['requested_iterations_per_restart'] == 7
        work = replay(data[0], fitted)
        if expected_assignments is None:
            assert fitted['visited_tops'] == 5
            assert work == 21 * sum(b['status'] == 'FITTED' for b in fitted['branches'])
        else:
            assert fitted['status'] == 'UNKNOWN_SAFETY_LIMIT' and work == 0 and not fitted['branches']
    assert gates['renamings'] == renaming_gate(data[0])
    return {'tiny_cases': 64, 'oracle_zero_cases': oracle_zero_cases, 'oracle_zero_misses': misses,
            'global_assignments_replayed': assignments, 'codec_roundtrips': 8, 'codec_corruption_negatives': 16,
            'explicit_admission_negatives': 2, 'token_renamings': 16, 'top_tables_checked': 80,
            'budget_assignments': gates['budget']['global_assignments'], 'zero_deadline_unknown_preserved': True}


def main():
    path = ROOT / 'results/unknown_top.json'
    output = ROOT / 'results/unknown_top_audit.json'
    assert not output.exists(), 'Preserve original N42 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-unknown-top-v1' and report['seed'] == SEED
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open' and report['analysis_symbols_loaded'] == 1036
    assert report['initial_top_supplied_to_fitter'] is False
    assert report['Noita_fits'] == report['language_fits'] == report['translation_fits'] == report['control_fits'] == 0
    assert report['run_status'] == 'finished;independent audit pending;synthetic only'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sha(ROOT / 'results/reserve_assignment.json') == 'ca21d1e16a4ceffc37bfb59def4474e0f7b9bdcc39cb6b7b65f8ab60b5c6ea4b'
    assert sha(ROOT / 'results/reserve_assignment_audit.json') == '4e845ba9ed49be663526ce70ee798ce1aec7a23b95e020b838af682d69557cd7'
    for name, version in (('numpy', '2.5.4'), ('scipy', '1.18.1')):
        dependency = report['dependencies'][name]
        assert dependency['version'] == version
        assert sha(dependency['binary_path']) == dependency['binary_sha256']
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    preflight = json.loads((ROOT / 'results/unknown_top_preflight.json').read_text())
    gates = audit_preflight(preflight)
    assert preflight['gates']['capability_gate_passed'] is True
    values = old.resource()
    assert len(values) == report['normalized_source_length'] == 431462
    assert len(report['plants']) == len(report['input_availability']) == 8
    audit = {'schema': 'eyes-unknown-top-audit-v1', 'report_sha256': sha(path), 'checker_sha256': sha(Path(__file__)),
             'preflight': gates, 'plants': [], 'global_assignments_certified': 0,
             'invariances_verified': 0, 'visited_tops_verified': 0, 'restarts_verified': 0,
             'scope': 'Full mechanical synthetic recovery only, not Noita/language/meaning/uniqueness.'}
    for i, entry in enumerate(report['plants']):
        p = make_plant(i, values)
        assert report['input_availability'][i] == {k: p[k] for k in ('index', 'offset', 'status')}
        if p['status'] != 'AVAILABLE':
            assert entry == p
            audit['plants'].append({'index': i, 'status': p['status']})
            continue
        raw = p['raw']
        training = {name: row[:2 * len(row) // 3] for name, row in raw.items()}
        assert entry['index'] == i and entry['offset'] == p['offset']
        assert entry['raw_sha256'] == digest(raw) and entry['prefix_sha256'] == digest(training)
        assert entry['plain_sha256'] == digest(p['plain'])
        assert entry['planted_key_sha256'] == digest({'initial': p['initial'], 'selectors': p['selectors']})
        assert entry['prefix_raw_coverage'] == sorted({c for row in training.values() for c in row})
        assert entry['invariances'] == invariances(p)
        audit['invariances_verified'] += 16
        seen = sorted({c for row in raw.values() for c in row})
        if seen != list(range(83)):
            assert entry['status'] == 'UNKNOWN_COVERAGE' and entry['full_raw_coverage'] == seen and 'fit' not in entry
        else:
            fitted = entry['fit']
            assert entry['status'] == fitted['status']
            assert fitted['seed'] == SEED + 500 + i and fitted['n'] == 83 and fitted['cap'] == 26
            assert fitted['requested_restarts_per_top'] == 8 and fitted['requested_iterations_per_restart'] == 50
            audit['global_assignments_certified'] += replay(training, fitted)
            audit['visited_tops_verified'] += fitted['visited_tops']
            audit['restarts_verified'] += fitted['restarts']
            if fitted['selected'] is not None:
                assert entry['diagnosis'] == diagnosis(p, fitted)
            else:
                assert 'diagnosis' not in entry
        audit['plants'].append({'index': i, 'status': entry['status'],
                                'correct_top': entry.get('diagnosis', {}).get('correct_top', False),
                                'exact_full_key': entry.get('diagnosis', {}).get('exact_full_key', False),
                                'full_recovery_gate_passed': entry.get('diagnosis', {}).get('full_recovery_gate_passed', False)})
        print('Full all-top/trace/dual/diagnostic replay passed plant', i, entry['status'], flush=True)
    assert report['visited_tops'] == audit['visited_tops_verified'] <= 664
    assert report['restarts'] == audit['restarts_verified'] <= 5312
    assert report['global_assignments'] == audit['global_assignments_certified'] <= 265600
    gate = all(p['status'] == 'FINISHED' and p.get('diagnosis', {}).get('full_recovery_gate_passed', False) for p in report['plants'])
    assert report['full_capability_gate_passed'] == gate
    audit['full_capability_gate_passed'] = gate
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS:every admitted top/whole trace/integer matching/mask/budget/source/key/split/gate checked')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
