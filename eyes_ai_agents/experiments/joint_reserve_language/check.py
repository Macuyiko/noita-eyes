"""Independent N44 physical/word-key/scalar-mask/selection/control audit.

Imports audited checkers, never new fitters or matching/annealing backends.
"""
import copy
import hashlib
import json
import math
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.unknown_top import check as mechanical
from experiments.witness_letters import check as letters
from experiments.latin_language import check as rawcheck

NAMES, LENGTHS = mechanical.NAMES, mechanical.LENGTHS
digest, sha = mechanical.digest, mechanical.sha


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N44|2026102844|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def source():
    path = ROOT / 'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(path) == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    lines = path.read_bytes().decode('utf-8-sig').splitlines(keepends=True)
    a = next(i for i, line in enumerate(lines) if line.startswith('*** START OF ')) + 1
    b = next(i for i, line in enumerate(lines) if line.startswith('*** END OF '))
    text = ''.join(c for c in unicodedata.normalize('NFC', ''.join(lines[a:b])).lower() if c in 'abcdefghijklmnopqrstuvwxyz')
    assert len(text) == 332392 and hashlib.sha256(text.encode()).hexdigest() == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    return [ord(c) - 97 for c in text]


def plant(i, values):
    offset = 5000 + 2000 * i
    passage = values[offset:offset + 1036]
    if len(passage) != 1036:
        return {'index': i, 'offset': offset, 'status': 'UNKNOWN_UNAVAILABLE_INPUT', 'available_cells': len(passage)}
    rng = random.Random(seed('plant', i))
    initial = rng.sample(range(83), 83)
    selectors = rng.sample(range(1, 83), 26)
    plain, raw, at = {}, {}, 0
    for name, n in zip(NAMES, LENGTHS):
        plain[name] = passage[at:at + n]
        raw[name] = mechanical.old.physical([selectors[c] for c in plain[name]], initial)
        at += n
    return {'index': i, 'offset': offset, 'status': 'AVAILABLE', 'initial': initial,
            'selectors': selectors, 'plain': plain, 'raw': raw}


def overlap_check(plants):
    prior = defaultdict(list)
    for name in ('reserve_assignment', 'unknown_top'):
        report = json.loads((ROOT / f'results/{name}.json').read_text())
        for p in report['plants']:
            if 'planted_key_sha256' in p:
                prior[p['planted_key_sha256']].append([name, p['index']])
    seen, rows = set(), []
    for p in plants:
        if p['status'] != 'AVAILABLE':
            rows.append({'index': p['index'], 'status': p['status']})
            continue
        key = digest({'initial': p['initial'], 'selectors': p['selectors']})
        rows.append({'index': p['index'], 'key_sha256': key, 'prior_matches': prior.get(key, []),
                     'duplicate_within_new_plants': key in seen,
                     'status': 'UNKNOWN_EXPOSED_KEY' if key in prior or key in seen else 'UNEXPOSED_KEY'})
        seen.add(key)
    return rows


def view(raw, H, best, n=83):
    labels = [c for c in range(n) if c != H]
    q, mask = best['q'], best['mask']
    assert sorted(q) == list(range(n - 1))
    initial = [H] + sorted(labels, key=lambda c: q[labels.index(c)])
    ranks = {name: mechanical.old.physical_decode(row, initial) for name, row in raw.items()}
    assert {name: mechanical.old.physical(row, initial) for name, row in ranks.items()} == raw
    _, streams, _, _, _ = mechanical.old.occurrences(raw, H, n)
    assert ranks == {name: [1 + (q[b] + t) % (n - 1) for b, t in events] for name, events in streams.items()}
    lookup = [d + 1 for d in mask]
    ids = {name: [lookup.index(h) if h in lookup else -1 for h in row] for name, row in ranks.items()}
    seen = sorted({c for row in ids.values() for c in row[:2 * len(row) // 3]})
    assert -1 not in seen
    return {'top': H, 'q': q, 'mask': mask, 'labels': labels, 'anchor': labels[q.index(0)],
            'initial_deck': initial, 'rank_rows': ranks, 'symbol_rows': ids, 'seen_ids': seen,
            'lookup_by_panel': {name: lookup for name in raw},
            'supported': {name: [c in seen for c in row] for name, row in ids.items()},
            'full_selector_support': sorted({h for row in ranks.values() for h in row}),
            'full_frozen_mask_extension': all(h in lookup for row in ranks.values() for h in row),
            'raw_sha256': digest(raw), 'symbol_sha256': digest(ids)}


def common_mask(pool):
    if not pool:
        return None
    return {name: [all(v['supported'][name][t] for v in pool) for t in range(len(pool[0]['symbol_rows'][name]))]
            for name in pool[0]['symbol_rows']}


def render(v, key):
    return {name: ''.join(chr(97 + key[c]) if c >= 0 and c in v['seen_ids'] else '?' for c in row)
            for name, row in v['symbol_rows'].items()}


def masked_score(v, key, language, support, suffix=True):
    known, windows, markov = [], [], 0.
    for name, row in v['symbol_rows'].items():
        first = len(row) * 2 // 3 if suffix else 0
        for t in range(first, len(row)):
            if support[name][t]:
                assert row[t] >= 0 and row[t] in v['seen_ids']
                known.append(key[row[t]])
        for t in range(first, len(row) - 3):
            if False not in support[name][t:t + 4]:
                code = 0
                for c in row[t:t + 4]:
                    code = code * 26 + key[c]
                markov += float(language['quad_scores'][code])
                windows.append([name, t])
    counts, length = Counter(known), len(known)
    prior = -sum(count * math.log(count / (length * float(language['unigrams'][c]))) for c, count in counts.items()) if length else 0.
    return {'total': markov + prior if length else None, 'markov': markov, 'monogram_prior': prior,
            'chars': length, 'windows': len(windows), 'window_indices': windows,
            'per_character': (markov + prior) / length if length else None}


def close(left, right):
    assert left.keys() == right.keys()
    for k in left:
        if isinstance(left[k], float):
            assert math.isclose(left[k], right[k], abs_tol=1e-6), (k, left[k], right[k])
        else:
            assert left[k] == right[k], k


def audit_pool(pool, result, language, case_index, restarts=8, proposals=250000):
    assert result['case_index'] == case_index and result['candidate_tops'] == [v['top'] for v in pool]
    assert len(result['records']) <= len(pool)
    usable = []
    for i, record in enumerate(result['records']):
        v = pool[i]
        assert record['top'] == v['top'] and record['symbol_sha256'] == digest(v['symbol_rows'])
        letters.audit_fit(record['fit'], v['symbol_rows'], language, seed('letters', case_index, v['top']), restarts, proposals, False)
        if record['fit']['status'] == 'HEURISTIC_CANDIDATE':
            usable.append(i)
    selected = max(usable, key=lambda i: (result['records'][i]['fit']['restarts'][result['records'][i]['fit']['selected_restart']]['training_score'], -result['records'][i]['top'])) if usable else None
    finished = len(result['records']) == len(pool) and len(usable) == len(pool)
    status = 'UNKNOWN_NO_ZERO_CANDIDATE' if not pool else 'FINISHED' if finished else 'UNKNOWN_INCOMPLETE_CANDIDATES'
    assert result['status'] == status and result['incumbent_index'] == selected
    assert result['selected_index'] == (selected if finished else None)
    assert result['letter_fits'] == len(result['records'])
    assert result['restarts'] == sum(len(r['fit']['restarts']) for r in result['records'])
    assert result['proposals'] == sum(sum(e['proposals'] for e in r['fit']['restarts']) for r in result['records'])
    return result['proposals']


def audit_evaluation(pool, fitted, stored, language, common=None):
    if fitted['status'] != 'FINISHED':
        assert stored is None
        return
    at = fitted['selected_index']
    v, key = pool[at], fitted['records'][at]['fit']['mapping']
    own = v['supported']
    compare = common if common is not None else common_mask(pool)
    assert stored['selected_top'] == v['top'] and stored['selected_view_index'] == at
    assert stored['mapping_sha256'] == digest(key) and stored['frozen_text'] == render(v, key)
    assert stored['own_supported'] == own and stored['comparison_supported'] == compare
    assert stored['full_selector_count'] == len(v['full_selector_support'])
    assert stored['full_frozen_mask_extension'] == v['full_frozen_mask_extension']
    assert stored['unknown_cells'] == sum(not good for row in own.values() for good in row)
    close(stored['own_suffix_score'], masked_score(v, key, language, own))
    close(stored['comparison_suffix_score'], masked_score(v, key, language, compare))


def audit_case(raw, case, language, index):
    assert case['case_index'] == index
    fitted = case['mechanical']
    assert fitted['seed'] == seed('mechanical', index) and fitted['n'] == 83 and fitted['cap'] == 26
    assert fitted['requested_restarts_per_top'] == 8 and fitted['requested_iterations_per_restart'] == 50
    assignments = mechanical.replay({name: row[:2 * len(row) // 3] for name, row in raw.items()}, fitted)
    expected_pool = [view(raw, b['top'], b['best']) for b in fitted['branches']
                     if b['status'] == 'FITTED' and b['best']['error'] == 0] if fitted['status'] == 'FINISHED' else []
    assert case['pool'] == expected_pool and case['common_supported'] == common_mask(expected_pool)
    if fitted['status'] == 'FINISHED':
        proposals = audit_pool(expected_pool, case['letter_pool'], language, index)
        assert case['status'] == case['letter_pool']['status']
        audit_evaluation(expected_pool, case['letter_pool'], case['evaluation'], language, case['common_supported'])
    else:
        assert case['letter_pool'] is None and case['evaluation'] is None and case['status'] == fitted['status']
        proposals = 0
    return {'global_assignments': assignments, 'letter_proposals': proposals}


def diagnose(p, case):
    result = {'full_recovery_gate_passed': False}
    if case['evaluation'] is None:
        return result
    v = case['pool'][case['letter_pool']['selected_index']]
    H, initial = p['initial'][0], p['initial']
    correct = H == v['top']
    true_q = [(initial.index(c) - initial.index(v['anchor'])) % 82 for c in v['labels']] if correct else None
    exact = correct and v['q'] == true_q
    texts = case['evaluation']['frozen_text']
    hits, totals, membership = [0, 0], [0, 0], 0
    for name, row in p['plain'].items():
        for t, c in enumerate(row):
            side = int(t >= 2 * len(row) // 3)
            totals[side] += 1
            hits[side] += texts[name][t] == chr(c + 97)
            membership += side and v['symbol_rows'][name][t] >= 0
    result.update({'correct_top': correct, 'exact_reserve_q': exact,
                   'q_agreement_if_correct_top': sum(a == b for a, b in zip(v['q'], true_q)) if correct else None,
                   'training_hits': hits[0], 'training_total': totals[0], 'suffix_hits': hits[1], 'suffix_total': totals[1],
                   'training_accuracy': hits[0] / totals[0], 'suffix_accuracy': hits[1] / totals[1],
                   'suffix_mask_hits': membership, 'suffix_mask_membership': membership / totals[1]})
    result['full_recovery_gate_passed'] = case['status'] == 'FINISHED' and exact and 10 * membership >= 9 * totals[1] and all(10 * h >= 9 * n for h, n in zip(hits, totals))
    return result


def raw_mask(corpus):
    result = rawcheck.make_mask(corpus, rawcheck.copy_runs(corpus))
    pinned = json.loads((ROOT / 'results/conditional_gap.json').read_text())['mask_fixed_indices']
    assert {name: sorted(values) for name, values in result.items()} == pinned
    return result


def raw_control(corpus, pinned, j):
    return rawcheck.conditional_control(corpus, pinned, seed('raw-control', j))


def global_equivalent(left, right):
    pairs = [(a, b) for name in left for a, b in zip(left[name], right[name])]
    mapping, inverse = defaultdict(set), defaultdict(set)
    for a, b in pairs:
        mapping[a].add(b)
        inverse[b].add(a)
    return all(len(s) == 1 for s in mapping.values()) and all(len(s) == 1 for s in inverse.values())


def conditional_view(v, j):
    transformed = copy.deepcopy(v)
    rng, permutations = random.Random(seed('conditional-control', j, v['top'])), {}
    seen = set(v['seen_ids'])
    order = [name for name in NAMES if name in v['symbol_rows']] + sorted(set(v['symbol_rows']) - set(NAMES))
    for name in order:
        row = v['symbol_rows'][name]
        present = set(row[:2 * len(row) // 3])
        mapping = list(range(26))
        for global_flag, local_flag in ((False, False), (False, True), (True, False), (True, True)):
            members = [c for c in range(26) if (c in seen) == global_flag and (c in present) == local_flag]
            if not members:
                continue
            images = rng.sample(members, len(members))
            for c, image in zip(members, images):
                mapping[c] = image
        permutations[name] = mapping
        transformed['symbol_rows'][name] = [mapping[c] if c != -1 else -1 for c in row]
        transformed['lookup_by_panel'][name] = [v['lookup_by_panel'][name][mapping.index(c)] for c in range(26)]
        assert set(transformed['symbol_rows'][name][:2 * len(row) // 3]) == present
        assert [c in seen for c in transformed['symbol_rows'][name]] == v['supported'][name]
        coded = [transformed['lookup_by_panel'][name][c] if c >= 0 else v['rank_rows'][name][t]
                 for t, c in enumerate(transformed['symbol_rows'][name])]
        assert coded == v['rank_rows'][name]
        assert mechanical.old.physical(coded, v['initial_deck']) == mechanical.old.physical(v['rank_rows'][name], v['initial_deck'])
        assert sorted(Counter(row).values()) == sorted(Counter(transformed['symbol_rows'][name]).values())
    transformed['symbol_sha256'] = digest(transformed['symbol_rows'])
    changed = sum(a != b and a in seen for name, row in v['symbol_rows'].items()
                  for a, b in zip(row[:2 * len(row) // 3], transformed['symbol_rows'][name][:2 * len(row) // 3]))
    info = {'top': v['top'], 'permutations_sha256': digest(permutations), 'symbol_sha256': transformed['symbol_sha256'],
            'changed_supported_prefix_cells': changed, 'global_renaming_equivalent': global_equivalent(v['symbol_rows'], transformed['symbol_rows'])}
    return transformed, info


def mechanics_fixture(i):
    rng = random.Random(seed('preflight-mechanics', i))
    n = 5 if i % 2 == 0 else 7
    initial = rng.sample(range(n), n)
    active = rng.sample(range(1, n), 3)
    coded = {str(j): [rng.choice(active) for _ in range(size)] for j, size in enumerate((17, 19))}
    raw = {name: mechanical.old.physical(row, initial) for name, row in coded.items()}
    H = initial[0]
    labels = [c for c in range(n) if c != H]
    origin = initial.index(labels[0]) - 1
    best = {'q': [(initial.index(c) - 1 - origin) % (n - 1) for c in labels],
            'mask': sorted((h - 1 - origin) % (n - 1) for h in active)}
    return view(raw, H, best, n)


def masked_fixture(i):
    rng, rows = random.Random(seed('preflight-masked', i)), {}
    for j, size in enumerate((17, 19, 23)):
        cut = size * 2 // 3
        rows[str(j)] = [rng.randrange(20) for _ in range(cut)] + [rng.randrange(-1, 26) for _ in range(size - cut)]
    seen = sorted({c for row in rows.values() for c in row[:2 * len(row) // 3]})
    if i == 0:
        for row in rows.values():
            for t in range(2 * len(row) // 3, len(row)):
                row[t] = seen[t % len(seen)]
    key = rng.sample(range(26), 26)
    own = {name: [c in seen for c in row] for name, row in rows.items()}
    mask = {name: [good and rng.random() < .7 for good in flags] for name, flags in own.items()}
    if i == 0:
        mask = own
    if i == 1:
        mask = {name: [False] * len(row) for name, row in rows.items()}
    return {'symbol_rows': rows, 'seen_ids': seen, 'supported': own}, key, mask


def unknown_fixture(i):
    rng, rows = random.Random(seed('preflight-unknown', i)), {}
    for j, size in enumerate((15, 17, 19)):
        cut = 2 * size // 3
        rows[str(j)] = [rng.randrange(4) for _ in range(cut)] + [9 if t % 2 == 0 else -1 for t in range(size - cut)]
    return {'symbol_rows': rows, 'seen_ids': sorted({c for row in rows.values() for c in row[:2 * len(row) // 3]})}, rng.sample(range(26), 26)


def control_fixture(i):
    rng, pool = random.Random(seed('preflight-controls', i)), []
    for H in range(3):
        initial = [H] + rng.sample([c for c in range(83) if c != H], 82)
        active = rng.sample(range(1, 83), 26)
        rows = {}
        for j, size in enumerate((27, 29, 31)):
            cut = size * 2 // 3
            ids = [rng.randrange(20) for _ in range(cut)] + [rng.randrange(26) for _ in range(size - cut)]
            rows[str(j)] = [active[c] for c in ids]
        outside = min(set(range(1, 83)) - set(active))
        for row in rows.values():
            row[2 * len(row) // 3] = outside
        raw = {name: mechanical.old.physical(row, initial) for name, row in rows.items()}
        labels = [c for c in range(83) if c != H]
        origin = initial.index(labels[0]) - 1
        best = {'q': [(initial.index(c) - 1 - origin) % 82 for c in labels],
                'mask': sorted((h - 1 - origin) % 82 for h in active)}
        pool.append(view(raw, H, best))
    return pool


def code_hashes():
    here = ROOT / 'experiments/joint_reserve_language'
    paths = list(here.glob('*.py')) + [here / 'PROTOCOL.md', here / 'FIXTURES.md']
    for folder, names in (
        ('unknown_top', ('engine.py', 'check.py', 'PROTOCOL.md')),
        ('reserve_assignment', ('engine.py', 'check.py', 'inputs.py')),
        ('witness_letters', ('model.py', 'run.py', 'check.py')),
        ('homophonic_language', ('language.py', 'check.py', 'resources/en.txt')),
        ('latin_language', ('check.py',)),
        ('conditional_gap', ('check.py', 'contexts.json')),
        ('reserve_plaintext', ('resources/frankenstein.txt', 'resources/receipt.json', 'PROTOCOL.md')),
    ):
        paths += [ROOT / 'experiments' / folder / name for name in names]
    paths += [ROOT / name for name in ('data/corpus.json', 'data/relations.json', 'eyes.py',
              'results/conditional_gap.json', 'results/reserve_assignment.json', 'results/reserve_assignment_audit.json',
              'results/unknown_top.json', 'results/unknown_top_audit.json')]
    return {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in sorted(set(paths))}


def audit_preflight(report):
    assert report['schema'] == 'eyes-joint-reserve-language-preflight-v1'
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    language = letters.rebuild_language()
    assert report['model_sha256'] == language['model_sha256'] == '9c1d7dd7a1940577214f599c1739480704e170f4383e36df09b2c881c92baad0'
    gates = report['gates']
    letters.audit_gates(gates['legacy_letters'], language)
    assert len(gates['mechanics']) == len(gates['masked']) == 64
    for i in range(64):
        assert gates['mechanics'][i] == digest(mechanics_fixture(i))
        v, key, mask = masked_fixture(i)
        entry = gates['masked'][i]
        assert entry['view_sha256'] == digest(v) and entry['mapping_sha256'] == digest(key) and entry['mask_sha256'] == digest(mask)
        close(entry['score'], masked_score(v, key, language, mask))
    assert len(gates['unknown']) == len(gates['controls']) == 16
    for i in range(16):
        v, key = unknown_fixture(i)
        text = render(v, key)
        assert gates['unknown'][i] == digest(text)
        assert all(set(row[2 * len(row) // 3:]) == {'?'} for row in text.values())
        pool = control_fixture(i)
        pairs = [conditional_view(v, i) for v in pool]
        changed, records = [v for v, _ in pairs], [r for _, r in pairs]
        entry = gates['controls'][i]
        assert entry['pool_sha256'] == digest(pool) and entry['transformed_sha256'] == digest(changed)
        assert entry['common_mask_sha256'] == digest(common_mask(pool))
        assert common_mask(pool) == common_mask(changed)
        assert entry['metadata'] == {'index': i, 'candidates': records,
                                     'nondegenerate': all(r['changed_supported_prefix_cells'] > 0 and not r['global_renaming_equivalent'] for r in records)}
        assert entry['metadata']['nondegenerate']
    pool = control_fixture(0)
    changed = [conditional_view(v, 0)[0] for v in pool]
    for views, field, index, count in ((pool, 'budget', 100, 333), (changed, 'control_budget', 101, 333), (pool, 'deadline', 102, 0)):
        assert audit_pool(views, gates[field], language, index, 3, 37) == count
    assert gates['deadline']['status'] == 'UNKNOWN_INCOMPLETE_CANDIDATES'
    values = source()
    plants = [plant(i, values) for i in range(8)]
    overlaps = overlap_check(plants)
    assert gates['overlap_check'] == overlaps
    expected = [{'index': p['index'], 'offset': p['offset'], 'status': p['status'],
                 'raw_sha256': digest(p['raw']) if 'raw' in p else None,
                 'full_raw_coverage': len({c for row in p.get('raw', {}).values() for c in row})} for p in plants]
    assert gates['plants'] == expected
    assert gates['capability_gate_passed'] == all(r['status'] == 'UNEXPOSED_KEY' for r in overlaps)
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    pinned = raw_mask(corpus)
    assert len(gates['raw_controls']) == 16
    for j, entry in enumerate(gates['raw_controls']):
        raw, perms = raw_control(corpus, pinned, j)
        info = rawcheck.invariants(raw, corpus, pinned)
        assert entry == {'index': j, 'raw_sha256': digest(raw), 'permutations_sha256': digest(perms),
                         'changed_cells': info['changed_cells'], 'global_renaming_equivalent': info['global_renaming_equivalent']}
    assert gates['raw_control_gate_passed'] == all(r['changed_cells'] > 0 and not r['global_renaming_equivalent'] for r in gates['raw_controls'])
    return {'legacy_language_checks': True, 'mechanics': 64, 'masked_scores': 64, 'unknown_rows': 16,
            'pool_control_fixtures': 16, 'matched_pool_budget': 333, 'zero_pool_deadline_preserved': True,
            'new_key_overlap_check': overlaps, 'raw_control_gate_passed': gates['raw_control_gate_passed']}


def load_artifact(reference, name):
    assert reference['path'] == f'results/joint_reserve_language/{name}.json'
    path = ROOT / reference['path']
    assert sha(path) == reference['sha256']
    return json.loads(path.read_text())


def verify_calibration(report, language):
    """Can run before target work; imports no fitting or producer code."""
    values = source()
    plants = [plant(i, values) for i in range(8)]
    assert report['new_key_exposure_check'] == overlap_check(plants)
    assert len(report['calibration']) == 8
    results = []
    for i, (p, entry) in enumerate(zip(plants, report['calibration'])):
        assert entry['index'] == i
        if p['status'] != 'AVAILABLE':
            assert entry['status'] == p['status'] and 'artifact' not in entry
            results.append({'index': i, 'passed': False, 'status': entry['status']})
            continue
        seen = sorted({c for row in p['raw'].values() for c in row})
        if seen != list(range(83)):
            assert entry['status'] == 'UNKNOWN_COVERAGE' and entry['full_raw_coverage'] == seen and 'artifact' not in entry
            results.append({'index': i, 'passed': False, 'status': entry['status']})
            continue
        payload = load_artifact(entry['artifact'], f'plant_{i}')
        assert payload['index'] == i and payload['offset'] == p['offset']
        assert payload['raw_sha256'] == digest(p['raw']) and payload['plain_sha256'] == digest(p['plain'])
        assert payload['key_sha256'] == digest({'initial': p['initial'], 'selectors': p['selectors']})
        case = payload['case']
        work = audit_case(p['raw'], case, language, i)
        expected = diagnose(p, case)
        assert payload['diagnosis'] == entry['diagnosis'] == expected
        assert entry['status'] == case['status']
        results.append({'index': i, 'passed': expected['full_recovery_gate_passed'],
                        'status': case['status'], 'artifact_sha256': entry['artifact']['sha256'], **work})
        print('Independent N44 calibration replay passed', i, case['status'], flush=True)
    gate = all(r['passed'] for r in results)
    assert report['calibration_gate_passed'] == gate
    return {'gate_passed': gate, 'cases': results, 'checker_sha256': sha(Path(__file__))}


def empty_stats():
    return {'mechanical_fits': 0, 'global_assignments': 0, 'mechanical_restarts': 0, 'tops_visited': 0,
            'letter_fits': 0, 'letter_restarts': 0, 'letter_proposals': 0}


def accumulate_letters(stats, pool_result):
    if pool_result:
        stats['letter_fits'] += pool_result['letter_fits']
        stats['letter_restarts'] += pool_result['restarts']
        stats['letter_proposals'] += pool_result['proposals']


def accumulate_case(stats, case):
    stats['mechanical_fits'] += 1
    stats['global_assignments'] += case['mechanical']['global_assignments']
    stats['mechanical_restarts'] += case['mechanical']['restarts']
    stats['tops_visited'] += case['mechanical']['visited_tops']
    accumulate_letters(stats, case['letter_pool'])


def main():
    path = ROOT / 'results/joint_reserve_language.json'
    output = ROOT / 'results/joint_reserve_language_audit.json'
    assert not output.exists(), 'Preserve original N44 audit'
    report = json.loads(path.read_text())
    assert report['schema'] == 'eyes-joint-reserve-language-v1'
    assert report['coordinates'] == 'zero-based,header-inclusive,half-open' and report['analysis_symbols_loaded'] == 1036
    assert report['run_status'].startswith('finished;')
    for relative, expected in report['hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    assert sha(ROOT / 'data/corpus.json') == '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    for name, expected_version in (('numpy', '2.5.4'), ('scipy', '1.18.1'), ('numba', '0.68.1')):
        dependency = report['dependencies'][name]
        assert dependency['version'] == expected_version and sha(dependency['path']) == dependency['sha256']
    assert sha(report['dependencies']['llvmlite']['path']) == report['dependencies']['llvmlite']['sha256']
    preflight = json.loads((ROOT / 'results/joint_reserve_language_preflight.json').read_text())
    gates = audit_preflight(preflight)
    language = letters.rebuild_language()
    assert report['model_sha256'] == language['model_sha256']
    calibration = verify_calibration(report, language)
    stats = empty_stats()
    for i, entry in enumerate(report['calibration']):
        if 'artifact' in entry:
            accumulate_case(stats, load_artifact(entry['artifact'], f'plant_{i}')['case'])
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    pinned = raw_mask(corpus)
    assert report['raw_control_metadata'] == preflight['gates']['raw_controls']
    conditional_rank = None
    if not calibration['gate_passed'] or not gates['raw_control_gate_passed']:
        assert report['target'] is None and report['target_fits'] == 0
        assert not report['raw_controls'] and not report['conditional_controls']
        assert report['calibration_verified_before_target'] is False
    else:
        assert report['calibration_verified_before_target'] is True
        assert report['calibration_pre_target_audit'] == calibration
        assert report['target_fits'] == 1
        payload = load_artifact(report['target']['artifact'], 'target')
        assert payload['raw_sha256'] == digest(corpus)
        target = payload['case']
        audit_case(corpus, target, language, 8)
        accumulate_case(stats, target)
        assert report['target']['status'] == target['status']
        assert len(report['raw_controls']) == 16
        for j, entry in enumerate(report['raw_controls']):
            raw, _ = raw_control(corpus, pinned, j)
            rawcheck.invariants(raw, corpus, pinned)
            payload = load_artifact(entry['artifact'], f'raw_control_{j}')
            assert payload['raw_sha256'] == digest(raw)
            audit_case(raw, payload['case'], language, 9 + j)
            accumulate_case(stats, payload['case'])
            assert entry['index'] == j and entry['status'] == payload['case']['status']
            print('Independent N44 raw-control replay passed', j, flush=True)
        expected_pools, expected_meta = [], []
        if target['pool']:
            for j in range(16):
                pairs = [conditional_view(v, j) for v in target['pool']]
                new_pool, records = [v for v, _ in pairs], [r for _, r in pairs]
                expected_pools.append(new_pool)
                expected_meta.append({'index': j, 'candidates': records,
                                      'nondegenerate': all(r['changed_supported_prefix_cells'] > 0 and not r['global_renaming_equivalent'] for r in records)})
        passed = bool(expected_pools) and all(info['nondegenerate'] for info in expected_meta)
        assert report['conditional_control_gate_passed'] == passed
        if not passed:
            assert not report['conditional_controls']
        else:
            assert len(report['conditional_controls']) == 16
            scores = []
            for j, entry in enumerate(report['conditional_controls']):
                data = load_artifact(entry['artifact'], f'conditional_control_{j}')
                pool, metadata = expected_pools[j], expected_meta[j]
                assert data['pool'] == pool and data['metadata'] == metadata
                assert data['target_pool_sha256'] == digest(target['pool'])
                assert data['common_supported'] == target['common_supported'] == common_mask(pool)
                audit_pool(pool, data['letter_pool'], language, 25 + j)
                audit_evaluation(pool, data['letter_pool'], data['evaluation'], language, target['common_supported'])
                accumulate_letters(stats, data['letter_pool'])
                assert entry['index'] == j and entry['status'] == data['letter_pool']['status']
                if data['evaluation']:
                    scores.append(data['evaluation']['comparison_suffix_score'])
                print('Independent N44 matched-pool control passed', j, flush=True)
            if target['evaluation'] and len(scores) == 16:
                target_score = target['evaluation']['comparison_suffix_score']
                assert all(s['chars'] == target_score['chars'] and s['window_indices'] == target_score['window_indices'] for s in scores)
                if target_score['chars'] >= .9 * 348 and target_score['total'] is not None:
                    conditional_rank = sum(s['total'] < target_score['total'] for s in scores)
    assert report['stats'] == stats
    assert stats['mechanical_fits'] <= 25 and stats['global_assignments'] <= 830000
    assert stats['mechanical_restarts'] <= 16600 and stats['tops_visited'] <= 2075
    assert stats['letter_fits'] <= 3403 and stats['letter_restarts'] <= 27224 and stats['letter_proposals'] <= 6806000000
    audit = {'schema': 'eyes-joint-reserve-language-audit-v1', 'report_sha256': sha(path),
             'checker_sha256': sha(Path(__file__)), 'preflight': gates, 'calibration': calibration,
             'stats_verified': stats, 'target_fits': report['target_fits'],
             'conditional_suffix_controls_strictly_beaten_if_support_matched': conditional_rank,
             'scope': 'Method/data/replay/scalar/selection audit; not automatic historical solution or meaning.'}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS:N44independent mechanisms/map snapshots/schedules/controls/masks/selection/budgets')
    print('Audit SHA256:', sha(output))


if __name__ == '__main__':
    main()
