"""N55 independent retained-trace, original equations and source/LM audit.

No producer/native decoder imports and no new beam or source-offset search.
"""
import hashlib
import itertools
import json
import random
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.linear_language_beam import check

HERE = Path(__file__).resolve().parent
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def normalize(path):
    lines = Path(path).read_bytes().decode('utf-8-sig').splitlines()
    start = [i for i, s in enumerate(lines) if s.startswith('*** START OF ') and s.rstrip().endswith('***')]
    end = [i for i, s in enumerate(lines) if s.startswith('*** END OF ') and s.rstrip().endswith('***')]
    assert len(start) == len(end) == 1 and start[0] < end[0]
    text = unicodedata.normalize('NFC', '\n'.join(lines[start[0] + 1:end[0]])).lower()
    text = ''.join(c for c in text if 'a' <= c <= 'z')
    return [ord(c) - 97 for c in text], hashlib.sha256(text.encode()).hexdigest()


def language_check(report, unigram, quad):
    path = ROOT / 'experiments/homophonic_language/resources/en.txt'
    assert check.sha(path) == '922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0'
    values, text_hash = normalize(path)
    assert text_hash == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    train = values[:7 * len(values) // 10]
    assert len(train) == report['language_train_chars'] == 302023
    # Literal tuple counters, not the producer's bincount/numeric ngram encoding.
    c1 = Counter(train)
    c2 = Counter(zip(train, train[1:]))
    c3 = Counter(zip(train, train[1:], train[2:]))
    c4 = Counter(zip(train, train[1:], train[2:], train[3:]))
    total2 = Counter(train[:-1])
    total3 = Counter(zip(train[:-2], train[1:-1]))
    total4 = Counter(zip(train[:-3], train[1:-2], train[2:-1]))
    p1 = np.array([(c1[c] + 0.5) / (len(train) + 13) for c in range(26)], dtype=np.float64)
    assert np.array_equal(unigram, np.log(p1))
    p2 = {(a, b): (c2[a, b] + 20 * p1[b]) / (total2[a] + 20) for a, b in itertools.product(range(26), repeat=2)}
    p3 = {(a, b, c): (c3[a, b, c] + 20 * p2[b, c]) / (total3[a, b] + 20)
          for a, b, c in itertools.product(range(26), repeat=3)}
    expected = np.array([(c4[a, b, c, d] + 20 * p3[b, c, d]) / (total4[a, b, c] + 20)
                         for a, b, c, d in itertools.product(range(26), repeat=4)], dtype=np.float64)
    assert len(quad) == 26 ** 4 and np.allclose(quad, np.log(expected), rtol=0, atol=1e-14)
    assert hashlib.sha256(quad.astype('<f8').tobytes() + p1.astype('<f8').tobytes()).hexdigest() == report['language_model_sha256']
    return {'training_letters': len(train), 'scalar_quad_probabilities_checked': len(expected), 'unigrams_checked': 26}


def plant_check(p, source):
    i = p['index']
    number = int.from_bytes(hashlib.sha256(f'N55|2026102955|plant|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff
    rng = random.Random(number)
    q = [0, 1] + rng.sample(range(2, 83), 81)
    s = rng.sample(range(1, 83), 26)
    offset = rng.randrange(len(source) - 1036 + 1)
    assert (p['q'], p['s'], p['offset']) == (q, s, offset)
    at, events, truth = 0, [], []
    for panel, (name, n) in enumerate(zip(NAMES, LENGTHS)):
        plain = source[offset + at:offset + at + n]
        assert p['plain'][name] == plain and len(p['raw'][name]) == n
        coordinate, previous = 0, 0
        for t, c in enumerate(plain):
            coordinate = (coordinate + s[c]) % 83
            raw = q.index(coordinate)
            assert p['raw'][name][t] == raw
            if t < 2 * n // 3:
                events.append((panel, t, previous, raw))
                truth.append(c)
            previous = raw
        at += n
    assert at == 1036 and len(events) == len(truth) == 688
    assert p['key_sha256'] == check.digest({'q': q, 's': s})
    assert p['raw_sha256'] == check.digest(p['raw']) and p['plain_sha256'] == check.digest(p['plain'])
    return np.array(events, dtype=np.int64), truth


def first_drop(events, truth, arrays, depth, unigram, quad):
    matching = [True]
    dropped = None
    true_parent = None
    for d in range(depth):
        next_matching = []
        before = matching
        for rank in range(int(arrays['widths'][d + 1])):
            parent, c = int(arrays['parents'][d, rank]), int(arrays['letters'][d, rank])
            next_matching.append(before[parent] and c == truth[d])
        if not any(next_matching):
            dropped = d + 1
            true_parent = before.index(True)
            break
        assert sum(next_matching) == 1
        matching = next_matching
    assert dropped is not None
    score = check.scalar_score(events[:dropped], truth[:dropped], unigram, quad)
    last = int(arrays['widths'][dropped]) - 1
    cutoff = float(arrays['scores'][dropped - 1, last])
    # The true key independently satisfies every prefix equation: its absence
    # from a fully tested parent is due to the finite ranking, not an exclusion.
    valid, _ = check.necessary(events[:dropped], truth[:dropped], 83, 26)
    assert valid
    if score == cutoff:
        worst = (int(arrays['parents'][dropped - 1, last]), int(arrays['letters'][dropped - 1, last]))
        assert (true_parent, truth[dropped - 1]) > worst
    else:
        assert score < cutoff
    return {'first_drop_depth': dropped, 'true_child_score': score, 'retained_cutoff_score': cutoff,
            'cutoff_advantage_nats': cutoff - score, 'true_child_still_necessary_valid': True,
            'cause_at_drop': 'FINITE_LANGUAGE_RANKING_FRONTIER_NOT_CIPHER_INCONSISTENCY'}


def main():
    output = ROOT / 'results/linear_language_beam_audit.json'
    assert not output.exists(), 'Preserve original audit'
    path = ROOT / 'results/linear_language_beam.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    assert report['schema'] == 'eyes-linear-language-beam-v1'
    assert report['run_status'] == 'FINISHED_CAPABILITY_ONLY_FULL_AUDIT_PENDING'
    for relative, expected in report['hashes'].items():
        assert check.sha(ROOT / relative) == expected, relative
    preflight = json.loads((ROOT / 'results/linear_language_beam_preflight.json').read_text(encoding='utf-8'))
    assert check.verify_preflight(preflight) == report['preflight_admission']
    assert report['beam_width'] == 256 and report['extension_budget_per_plant'] == 4600000
    model_path = ROOT / report['language_arrays_path']
    assert check.sha(model_path) == report['language_arrays_sha256']
    with np.load(model_path, allow_pickle=False) as model:
        unigram, quad = model['log_unigram'], model['quad']
    language = language_check(report, unigram, quad)
    source_path = ROOT / report['source']['path']
    assert check.sha(source_path) == report['source']['sha256'] == '2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42'
    source, source_hash = normalize(source_path)
    assert source_hash == report['source']['normalized_sha256'] == '63244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433'
    assert len(source) == report['source']['normalized_letters'] == 332392
    old = json.loads((ROOT / 'results/source_linear.json').read_text(encoding='utf-8'))['plant_inputs']
    old += [v['plant'] for v in json.loads((ROOT / 'results/kalevala_source_preflight.json').read_text(encoding='utf-8'))['calibration']]
    old_keys = {p['key_sha256'] for p in old}
    seen_keys, results, tests, prefix_scores, gates = set(), [], 0, 0, []
    assert len(report['plant_inputs']) == len(report['calibration']) == 8
    for i, (p, entry) in enumerate(zip(report['plant_inputs'], report['calibration'])):
        assert p['index'] == entry['index'] == i
        events, truth = plant_check(p, source)
        assert p['key_sha256'] not in old_keys and p['key_sha256'] not in seen_keys
        seen_keys.add(p['key_sha256'])
        coverage = sorted({c for row in p['raw'].values() for c in row[:len(row) * 2 // 3]})
        assert entry['prefix_labels'] == coverage
        if entry['status'] == 'UNKNOWN_COVERAGE':
            assert len(coverage) != 83 and entry['fit'] is None
            gates.append(False)
            results.append({'index': i, 'status': entry['status']})
            continue
        assert coverage == list(range(83))
        fit = entry['fit']
        trace_path = ROOT / fit['trace_path']
        assert check.sha(trace_path) == fit['trace_sha256']
        with np.load(trace_path, allow_pickle=False) as archive:
            arrays = {key: archive[key] for key in archive.files}
        assert np.array_equal(arrays['events'], events)
        depth, scored = check.trace_check(events, arrays, unigram, quad, 256, 4600000)
        assert depth == fit['depth_completed']
        assert fit['extensions_tested'] == int(arrays['reasons'].sum())
        assert fit['state_reconstructions'] == int(arrays['widths'][1:].sum())
        assert fit['status_code'] == 1 and entry['status'] == 'UNKNOWN_BEAM_EMPTY'
        assert depth < 688 and int(arrays['reasons'][depth, 0]) == 0
        assert int(arrays['reasons'][depth].sum()) == 26 * int(arrays['widths'][depth])
        assert not np.any(arrays['reasons'][depth + 1:])
        assert not np.any(arrays['widths'][depth + 1:])
        assert fit['extensions_tested'] < 4600000
        guessed = check.unpack(arrays['parents'], arrays['letters'], depth, 0)
        assert guessed == fit['guessed_prefix'] and len(guessed) == depth
        assert fit['selected_or_diagnostic_score'] == float(arrays['scores'][depth - 1, 0])
        assert fit['selected_or_diagnostic_score'] == check.scalar_score(events[:depth], guessed, unigram, quad)
        forms, known = arrays['final_forms'], arrays['final_known']
        assert forms.shape == (109, 27) and known.shape == (83,)
        assert np.all((forms >= 0) & (forms < 83)) and np.all((known == 0) | (known == 1))
        check.selected_check(events[:depth], guessed, forms, known, 83, 26)
        projection = {'q': [int(forms[c, -1]) if known[c] and not np.any(forms[c, :-1]) else None for c in range(83)],
                      's': [int(row[-1]) if not np.any(row[:-1]) else None for row in forms[83:]]}
        assert projection == fit['diagnostic_projection']
        assert fit['full_candidate'] is False and fit['evaluation'] is None
        diagnosis = first_drop(events, truth, arrays, depth, unigram, quad)
        assert diagnosis['first_drop_depth'] == fit['post_run_diagnosis']['first_true_prefix_drop_depth']
        assert fit['post_run_diagnosis']['post_selection_only'] and fit['post_run_diagnosis']['no_refit_or_truth_branch_rescue']
        assert fit['post_run_diagnosis']['true_prefix_score_at_reached_depth'] == check.scalar_score(events[:depth], truth[:depth], unigram, quad)
        gates.append(False)
        tests += fit['extensions_tested']
        prefix_scores += scored
        results.append({'index': i, 'status': entry['status'], 'depth': depth, 'extensions_tested': fit['extensions_tested'],
                        'retained_prefix_scores_verified': scored, 'full_candidate': False,
                        'post_run_ranking_diagnosis': diagnosis})
        print('Verified plant', i, 'empty at depth', depth, 'retained scalar prefixes', scored,
              'true prefix ranking drop', diagnosis['first_drop_depth'], flush=True)
    assert report['full_gate_passed'] == all(gates) is False
    assert report['actual_extensions_tested'] == tests
    assert report['target_fits'] == report['real_control_fits'] == report['finite_source_candidates_searched'] == 0
    assert report['analysis_symbols_loaded_for_integrity_only'] == 1036 and report['training_cells'] == 688 and report['suffix_cells'] == 348
    audit = {'schema': 'eyes-linear-language-beam-audit-v1', 'result_sha256': check.sha(path),
             'auditor_sha256': check.sha(Path(__file__)), 'checker_sha256': check.sha(Path(check.__file__)),
             'language_checks': language, 'plants': results, 'extensions_accounted': tests,
             'retained_prefix_scores_verified': prefix_scores, 'full_gate_passed': False,
             'target_fits': 0, 'real_control_fits': 0, 'full_candidates': 0,
             'native_or_optimizer_calls_by_this_audit': 0,
             'scope': 'Independent source/key/wheel, scalar retained-frontier scores, direct107variable diagnostic projections, exact counters and postselection true-prefix-rank diagnosis.',
             'limitations': ['No independent replay of every rejected full-size child or discarded beam candidate; no global-optimality/exclusion claim.',
                             'A necessary affine survivor or last diagnostic prefix is not a complete finite-field key/meaningful plaintext.',
                             'Separate same-agent implementation, not independent human review or authenticated historical execution.']}
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('PASS N55 independent retained-trace/direct-equation/source/key/score/admission audit')
    print('Audit SHA256:', check.sha(output))


if __name__ == '__main__':
    main()
