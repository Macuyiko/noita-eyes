"""Synthetic-only map recovery from initial-deck-invariant repeated-card ranks."""
import json
import math
import sys
import time
from pathlib import Path

import numba
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'experiments/homophonic_language'))
from eyes import NAMES, load_corpus
from language import MODES, build_model, digest, file_hash, monogram_table, windows
from experiments.homophonic_language.run import layout, gram_score, trial_delta
from experiments.keyed_rank.run import plant

SEED = 2026102712
RESTARTS = 8
PROPOSALS = 250_000
SECONDS_LIMIT = 600


def repeat_codes(corpus):
    result = {}
    for name in NAMES:
        recent, output = [], []
        for card in corpus[name]:
            if card in recent:
                rank = recent.index(card)
                assert rank > 0, 'rank0 would collide with the fixed missing sentinel'
                output.append(rank)
                recent.remove(card)
            else:
                output.append(0)
            recent.insert(0, card)
        result[name] = output
    return result


def marginal_model(mode):
    base = build_model(mode)
    values, size = base['values'][:base['train_chars']], base['size']
    codes = ((values[:-3] * size + values[1:-2]) * size + values[2:-1]) * size + values[3:]
    counts = np.bincount(codes, minlength=size ** 4).reshape((size,) * 4).astype(float)
    p = base['unigrams']
    product = p[:, None, None, None] * p[None, :, None, None] * p[None, None, :, None] * p[None, None, None, :]
    joint = (counts + 20 * product) / (len(codes) + 20)
    assert math.isclose(float(joint.sum()), 1.0)
    table = np.empty((size + 1,) * 4, dtype=float)
    for mask in range(16):
        missing = tuple(i for i in range(4) if mask & (1 << i))
        indices = tuple(size if i in missing else slice(0, size) for i in range(4))
        table[indices] = joint.sum(axis=missing) if missing else joint
    assert np.all(table > 0)
    quad = np.log(table).ravel()
    return dict(base, quad_scores=quad, quad_size=size + 1,
                marginal_model_sha256=__import__('hashlib').sha256(quad.astype('<f8').tobytes() + p.astype('<f8').tobytes()).hexdigest())


def training(coded):
    return [np.asarray(coded[name][:2 * len(coded[name]) // 3], dtype=np.int64) for name in NAMES]


def suffix(coded):
    return [np.asarray(coded[name][2 * len(coded[name]) // 3:], dtype=np.int64) for name in NAMES]


def mono_table(segments, model):
    total = sum(map(len, segments))
    known = sum(int(np.count_nonzero(segment)) for segment in segments)
    assert known > 0
    table = np.zeros((model['size'] + 1, total + 1), dtype=float)
    table[:model['size'], :known + 1] = monogram_table(known, model['unigrams'])
    return table


def score(segments, key, model):
    base, missing = model['quad_size'], model['size']
    decoded = [np.asarray(key, dtype=np.int64)[segment] for segment in segments]
    grams = windows(decoded)
    indices = ((grams[:, 0] * base + grams[:, 1]) * base + grams[:, 2]) * base + grams[:, 3]
    gram_total = float(model['quad_scores'][indices].sum())
    sequence = np.concatenate(decoded)
    counts = np.bincount(sequence[sequence != missing], minlength=missing)
    length = int(counts.sum())
    valid = counts > 0
    prior = -float(np.sum(counts[valid] * np.log(counts[valid] / (length * model['unigrams'][valid]))))
    return {'total': gram_total + prior, 'marginal_quadgrams': gram_total,
            'known_monogram_prior': prior, 'known_characters': length, 'windows': len(grams)}


@njit
def anneal(grams, glyph_counts, affected, affected_sizes, quad, mono, probabilities, steps, seed):
    np.random.seed(seed)
    size, base = len(probabilities), len(probabilities) + 1
    cumulative = np.cumsum(probabilities)
    key = np.empty(83, dtype=np.int64)
    key[0] = size
    for rank in range(1, 83):
        key[rank] = min(np.searchsorted(cumulative, np.random.random()), size - 1)
    letter_counts = np.zeros(base, dtype=np.int64)
    for rank in range(83):
        letter_counts[key[rank]] += glyph_counts[rank]
    scores = np.empty(len(grams), dtype=float)
    total = 0.0
    for index in range(len(grams)):
        scores[index] = gram_score(key, grams[index], quad, base)
        total += scores[index]
    for letter in range(base):
        total += mono[letter, letter_counts[letter]]
    best, best_key = total, key.copy()
    touched = np.empty(len(grams), dtype=np.int64)
    trial_scores = np.empty(len(grams), dtype=float)
    marks = np.zeros(len(grams), dtype=np.int64)
    accepted = 0
    for step in range(steps):
        first = np.random.randint(1, 83)
        second = -1
        old = key[first]
        if np.random.random() < 0.8:
            new = np.random.randint(size)
        else:
            second = np.random.randint(1, 83)
            new = key[second]
        if old == new:
            continue
        delta, length, mass = trial_delta(key, first, second, new, glyph_counts, letter_counts, grams,
            affected, affected_sizes, quad, mono, base, scores, marks, step + 1, touched, trial_scores)
        temperature = 15.0 * math.exp(math.log(0.5 / 15.0) * step / max(steps - 1, 1))
        if delta >= 0 or np.random.random() < math.exp(delta / temperature):
            accepted += 1
            letter_counts[old] -= mass
            letter_counts[new] += mass
            for item in range(length):
                scores[touched[item]] = trial_scores[item]
            total += delta
            if total > best:
                best, best_key = total, key.copy()
        else:
            key[first] = old
            if second >= 0:
                key[second] = new
    return best, best_key, accepted


def fit(coded, model, seed):
    segments = training(coded)
    arrays, mono = layout(segments), mono_table(segments, model)
    started, restarts, best, selected = time.monotonic(), [], -math.inf, None
    for restart in range(RESTARTS):
        if time.monotonic() - started >= SECONDS_LIMIT:
            return {'status': 'UNKNOWN_TIMEOUT', 'restarts': restarts}
        total, key, accepted = anneal(*arrays, model['quad_scores'], mono, model['unigrams'], PROPOSALS, seed + restart)
        recomputed = score(segments, key, model)
        assert math.isclose(total, recomputed['total'], abs_tol=1e-6), (total, recomputed)
        assert key[0] == model['size']
        restarts.append({'seed': seed + restart, 'proposals': PROPOSALS, 'score': recomputed['total'],
                         'mapping': key.tolist(), 'mapping_sha256': digest(key.tolist()), 'accepted': int(accepted)})
        if total > best:
            best, selected = total, key.copy()
    assert selected is not None
    key = selected.tolist()
    return {'status': 'HEURISTIC_CANDIDATE', 'mapping': key, 'mapping_sha256': digest(key), 'restarts': restarts,
            'training_score': score(segments, key, model), 'selection': 'highest training score only',
            'seconds': round(time.monotonic() - started, 6)}


def evaluate(fitted, coded, plain, model):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        return {'passed': False, 'fit': fitted}
    key = fitted['mapping']
    scores = {'training': fitted['training_score'], 'suffix': score(suffix(coded), key, model)}
    accuracy, coverage, baselines = {}, {}, {}
    for label, is_suffix in (('training', False), ('suffix', True)):
        good = total = all_cells = 0
        for name in NAMES:
            cut = 2 * len(coded[name]) // 3
            start, end = (cut, len(coded[name])) if is_suffix else (0, cut)
            for index in range(start, end):
                all_cells += 1
                rank = coded[name][index]
                if rank:
                    total += 1
                    good += key[rank] == plain[name][index]
        accuracy[label] = good / total
        coverage[label] = {'known': total, 'total': all_cells}
        segments = suffix(coded) if is_suffix else training(coded)
        baselines[label] = max(score(segments, [model['size']] + [letter] * 82, model)['total']
                               for letter in range(model['size']))
    passed = min(accuracy.values()) >= 0.9 and all(scores[label]['total'] > baselines[label] for label in scores)
    texts = {name: ''.join(model['alphabet'][key[rank]] if rank else '?' for rank in coded[name]) for name in NAMES}
    return {'passed': passed, 'fit': fitted, 'scores': scores, 'accuracy_at_repeats': accuracy,
            'coverage': coverage, 'best_constant_scores': baselines, 'frozen_masked_text': texts}


def main():
    # This is the only target load: its values never enter fitting or masking.
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    resources = ROOT / 'experiments/homophonic_language'
    receipt = json.loads((resources / 'resources/receipt.json').read_text())
    report = {'schema': 'eyes-repeat-rank-map-capability-v1', 'seed': SEED,
        'coordinates': 'zero-based, header-inclusive, half-open', 'target_use': 'full panel lengths and hashes ONLY',
        'budget': {'restarts': RESTARTS, 'proposals_per_restart': PROPOSALS, 'seconds_per_fit': SECONDS_LIMIT},
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'PROTOCOL.md', HERE / 'test_engine.py',
            resources / 'language.py', resources / 'run.py', resources / 'resources/receipt.json',
            resources / 'resources/en.txt', resources / 'resources/fi.txt', ROOT / 'experiments/keyed_rank/run.py')},
        'versions': {'numba': numba.__version__, 'numpy': np.__version__}, 'lengths': lengths, 'modes': {},
        'limitations': ['Synthetic-only map gate; no Noita key/deck/map or control fitting.',
            'Only repeated-card positions can be decoded without an initial deck under this hypothesis.',
            'A passed gate would require a new complete-key protocol; failure excludes no cipher/language.',
            'No historical mechanism, key, plaintext or language is established.'], 'run_status': 'running'}
    output = ROOT / 'results/repeat_rank_language.json'

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    # Compile without spending fitting budget; no target or planted evaluation.
    model = marginal_model(MODES[0])
    segments = [np.array([0, 1, 2, 0, 3, 1], dtype=np.int64)]
    anneal(*layout(segments), model['quad_scores'], mono_table(segments, model), model['unigrams'], 8, SEED)
    for mode_index, mode in enumerate(MODES):
        model = marginal_model(mode)
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        info = {'alphabet': model['alphabet'], 'source_model_sha256': model['model_sha256'],
                'marginal_model_sha256': model['marginal_model_sha256'], 'recoveries': []}
        report['modes'][mode] = info
        save()
        for index in range(2):
            seed = SEED + 10000 * mode_index + 100 + index
            raw, ranks, plain, key, attempts = plant(model, lengths, index + 2, seed)
            coded = repeat_codes(raw)
            assert all(rank == 0 or rank == ranks[name][i] for name in NAMES for i, rank in enumerate(coded[name]))
            frozen = fit(coded, model, seed + 1000)
            evaluated = evaluate(frozen, coded, plain, model)
            info['recoveries'].append(dict(evaluated, seed=seed, fit_seed=seed + 1000,
                resource_reserved_offset=18000 + 3000 * index, carrier_attempts=attempts,
                raw_sha256=digest(raw), ranks_sha256=digest(ranks), masked_ranks_sha256=digest(coded),
                plaintext_sha256=digest(plain), planted_key=key, planted_key_sha256=digest(key)))
            save()
            print(mode, index, evaluated.get('accuracy_at_repeats'), 'passed=', evaluated['passed'], flush=True)
        info['both_repeat_gates_passed'] = all(item['passed'] for item in info['recoveries'])
        save()
    report['run_status'] = 'finished; independent audit pending'
    save()
    print('Result SHA256:', file_hash(output), flush=True)


if __name__ == '__main__':
    main()
