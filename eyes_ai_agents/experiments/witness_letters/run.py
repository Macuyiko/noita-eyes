"""N34 supplied-mechanism letter recovery gate, then frozen B03candidate."""
import hashlib
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import numba

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.homophonic_language.language import build_model, score_segments
from experiments.witness_letters import model, check

SEED = 2026102834
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def plant(index, language):
    offset = 302023 + 5000 + 7000 * index
    values = language['values'][offset:offset + 1036].tolist()
    assert len(values) == 1036, 'UNEVALUATED_FIXED_RESOURCE_LENGTH'
    plain, at = {}, 0
    for name, size in zip(NAMES, LENGTHS):
        plain[name], at = values[at:at + size], at + size
    rng = random.Random(SEED + 100 + index)
    heads = rng.sample(range(1, 83), 26)
    operations = [[head] + rng.sample([x for x in range(83) if x != head], 82) for head in heads]
    letter_to_selector = rng.sample(range(26), 26)
    selectors = {name: [letter_to_selector[a] for a in row] for name, row in plain.items()}
    raw = model.replay(selectors, list(range(83)), operations)
    return offset, plain, selectors, raw, operations, letter_to_selector


def evaluate(fit, raw, language):
    if fit['status'] != 'HEURISTIC_CANDIDATE':
        return fit
    key = np.array(fit['mapping'])
    training, suffix = model.split(raw)
    fit['key_sha256'] = digest(fit['mapping'])
    fit['training_score'] = score_segments([key[np.array(row)] for row in training.values()], language)
    fit['suffix_score'] = score_segments([key[np.array(row)] for row in suffix.values()], language)
    fit['frozen_text'] = {name: ''.join(language['alphabet'][fit['mapping'][s]] for s in raw[name]) for name in NAMES}
    return fit


def preflight():
    language = build_model('en_letters')
    assert language['normalized_sha256'] == '3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331'
    assert language['model_sha256'] == '9c1d7dd7a1940577214f599c1739480704e170f4383e36df09b2c881c92baad0'
    for i in range(8):
        offset = 302023 + 5000 + 7000 * i
        assert len(language['values'][offset:offset + 1036]) == 1036
    counts = {'tiny_mechanical_roundtrips': 64, 'unavailable_head_negatives': 64,
              'swap_cache_checks': 100, 'short_kernel_replays': 32, 'budget_fixtures': 1,
              'global_map_invariances': 16}
    for i in range(64):
        rng = random.Random(SEED + 200000 + i)
        n = 5 if i % 2 else 7
        heads = rng.sample(range(1, n), 3)
        operations = [[h] + rng.sample([j for j in range(n) if j != h], n - 1) for h in heads]
        selectors = {'A': [rng.randrange(3) for _ in range(17)], 'B': [rng.randrange(3) for _ in range(19)]}
        raw = model.replay(selectors, list(range(n)), operations)
        assert model.decode(raw, list(range(n)), operations) == selectors
        assert check.inverse_decode(raw, list(range(n)), operations) == selectors
        try:
            model.decode({'A': [0]}, list(range(n)), operations)
        except ValueError:
            pass
        else:
            raise AssertionError('Unavailable head accepted')
        try:
            check.inverse_decode({'A': [0]}, list(range(n)), operations)
        except ValueError:
            pass
        else:
            raise AssertionError('Independent decoder accepted unavailable head')
    rng = random.Random(SEED + 300000)
    checks = []
    for i in range(100):
        raw = {name: [rng.randrange(26) for _ in range(27 + j)] for j, name in enumerate(NAMES[:3])}
        key = rng.sample(range(26), 26)
        grams, weights, _, affected, sizes, mono = model.layout(raw, language['unigrams'])
        a, b = rng.sample(range(26), 2)
        before = check.scalar_score(raw, key, language)['total']
        changed = key.copy()
        changed[a], changed[b] = changed[b], changed[a]
        incident = sorted(set(affected[a, :sizes[a]].tolist() + affected[b, :sizes[b]].tolist()))
        delta = mono[a, key[b]] + mono[b, key[a]] - mono[a, key[a]] - mono[b, key[b]]
        for at in incident:
            delta += (float(model.gram_score(grams[at], np.array(changed), language['quad_scores']))
                      - float(model.gram_score(grams[at], np.array(key), language['quad_scores']))) * int(weights[at])
        cached = sum(float(model.gram_score(g, np.array(changed), language['quad_scores'])) * int(w) for g, w in zip(grams, weights))
        cached += sum(mono[c, changed[c]] for c in range(26))
        assert math.isclose(cached, check.scalar_score(raw, changed, language)['total'], abs_tol=1e-8)
        assert math.isclose(before + delta, cached, abs_tol=1e-8)
        if i < 16:
            permutation = rng.sample(range(26), 26)
            renamed = {name: [permutation[s] for s in row] for name, row in raw.items()}
            adjusted = [key[permutation.index(t)] for t in range(26)]
            assert check.scalar_score(renamed, adjusted, language) == check.scalar_score(raw, key, language)
        if i < 32:
            aa, bb, u = model.schedule(SEED + 300000 + i, 37)
            result = model.kernel(np.array(key), grams, weights, affected, sizes, mono, language['quad_scores'], aa, bb, u)
            expected = check.replay_kernel(raw, key, language, aa, bb, u)
            assert result[0].tolist() == expected[0] and result[4].tolist() == expected[4]
            assert result[2:4] == tuple(expected[2:4])
            assert math.isclose(result[1], expected[1], abs_tol=1e-7) and math.isclose(result[5], expected[5], abs_tol=1e-7)
        checks.append({'raw_sha256': digest(raw), 'mapping_sha256': digest(key), 'before_score': before, 'after_score': cached})
    raw = {name: [rng.randrange(26) for _ in range(27 + j)] for j, name in enumerate(NAMES)}
    fixture = model.fit(raw, language, SEED + 400000, restarts=3, proposals=37)
    assert fixture['status'] == 'HEURISTIC_CANDIDATE' and fixture['proposals'] == 111
    check.audit_fit(fixture, raw, language, SEED + 400000, restarts=3, proposals=37, evaluated=False)
    independent = check.rebuild_language()
    assert np.allclose(independent['quad_scores'], language['quad_scores'], atol=1e-12)
    assert np.allclose(independent['unigrams'], language['unigrams'], atol=1e-14)
    return language, {'counts': counts, 'cache_checks': checks, 'budget_raw': raw, 'budget_fixture': fixture}


def main():
    output = ROOT / 'results/witness_letters.json'
    assert not output.exists(), 'Preserve original evaluated N34 report'
    language, gates = preflight()
    print('Preflight passed:', gates['counts'], flush=True)
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())['full']
    assert tuple(len(corpus[n]) for n in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    witness_path = ROOT / 'evidence/full_fit.json'
    assert sha(witness_path) == 'b6f3b1c950d62f5523f3394a20126da6fe248b419c5407555946c5edde641932'
    witness = json.loads(witness_path.read_text())
    selectors = model.decode(corpus, witness['initial_deck'], witness['operations'])
    assert selectors == witness['plaintexts'] and model.replay(selectors, witness['initial_deck'], witness['operations']) == corpus
    paths = (ROOT / 'data/corpus.json', witness_path, ROOT / 'provenance.json', HERE / 'model.py', Path(__file__),
             HERE / 'check.py', HERE / 'test_engine.py', HERE / 'PROTOCOL.md', HERE / 'SOURCE_AUDIT.md',
             ROOT / 'experiments/homophonic_language/language.py', ROOT / 'experiments/homophonic_language/resources/en.txt')
    report = {'schema': 'eyes-witness-letters-v1', 'seed': SEED, 'coordinates': 'zero-based,header-inclusive,half-open',
              'analysis_symbols_loaded': 1036, 'training_symbols': 688, 'suffix_symbols': 348,
              'language': {'mode': 'en_letters', 'model_sha256': language['model_sha256'],
                           'normalized_sha256': language['normalized_sha256']},
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths},
              'versions': {'python': sys.version, 'numpy': np.__version__, 'numba': numba.__version__},
              'gates': gates, 'decoded_selectors': selectors, 'selector_sha256': digest(selectors),
              'selector_counts': dict(sorted(Counter(s for row in selectors.values() for s in row).items())),
              'mechanical_key_fits': 0, 'full_plants': [], 'controls': [], 'target_admitted': False,
              'run_status': 'running',
              'limitations': ['Mechanical key fits entire ciphertext already; suffix tests only additional letter map.',
                              'Original authorship/crib/selection history unresolved; no historical key assumption.',
                              'Controls condition on decoded streams,not independent fitted shared-key GAK nulls.',
                              'English-only bijective letters is a hypothesis; no posthoc header/space/language variants.']}

    def save():
        output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')

    save()
    for i in range(8):
        offset, plain, symbols, raw, operations, truth = plant(i, language)
        assert model.decode(raw, list(range(83)), operations) == symbols
        fitted = evaluate(model.fit(symbols, language, SEED + 500 + i), symbols, language)
        passed = False
        accuracy = None
        if fitted['status'] == 'HEURISTIC_CANDIDATE':
            accuracy = check.accuracy(symbols, fitted['mapping'], plain)
            passed = min(accuracy.values()) >= .9
        report['full_plants'].append({'index': i, 'offset': offset, 'raw_sha256': digest(raw),
                                      'plaintext_sha256': digest(plain), 'selector_sha256': digest(symbols),
                                      'mechanical_key_sha256': digest(operations), 'letter_to_selector': truth,
                                      'letter_key_sha256': digest(truth), 'fit': fitted, 'accuracy': accuracy,
                                      'passed': passed, 'unobserved_raw_labels': sorted(set(range(83)) - set(sum(raw.values(), [])))})
        save()
        print('Plant', i, fitted['status'], accuracy, 'passed', passed, flush=True)
    if not all(entry['passed'] for entry in report['full_plants']):
        report['run_status'] = 'finished;capability gate incomplete;no target/control letter fits'
        save()
        return
    report['target_admitted'] = True
    report['target'] = evaluate(model.fit(selectors, language, SEED + 600), selectors, language)
    save()
    print('Target', report['target']['status'], flush=True)
    for i in range(16):
        rng = random.Random(SEED + 400 + i)
        mappings = {name: rng.sample(range(26), 26) for name in NAMES}
        raw = {name: [mappings[name][s] for s in selectors[name]] for name in NAMES}
        for name in NAMES:
            perm = mappings[name]
            reindexed = [witness['operations'][perm.index(t)] for t in range(26)]
            assert model.replay({name: raw[name]}, witness['initial_deck'], reindexed)[name] == corpus[name]
        fit = evaluate(model.fit(raw, language, SEED + 700 + i), raw, language)
        report['controls'].append({'index': i, 'permutations_sha256': digest(mappings),
                                   'selector_sha256': digest(raw), 'fit': fit})
        save()
        print('Control', i, fit['status'], flush=True)
    if report['target']['status'] == 'HEURISTIC_CANDIDATE' and all(e['fit']['status'] == 'HEURISTIC_CANDIDATE' for e in report['controls']):
        target = report['target']['suffix_score']['total']
        report['target_strictly_beats_controls'] = sum(e['fit']['suffix_score']['total'] < target for e in report['controls'])
    report['run_status'] = 'finished;independent audit pending'
    save()
    print('Report SHA256:', sha(output), flush=True)


if __name__ == '__main__':
    main()
