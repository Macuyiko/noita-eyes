"""Calibrated static raw-glyph homophonic search; see PROTOCOL.md."""
import json
import math
import random
import sys
import time
from pathlib import Path

import numba
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import NAMES, load_corpus, validate
from language import MODES, build_model, digest, file_hash, windows, score_segments, monogram_table

SEED = 2026102705
RESTARTS = 8
PROPOSALS = 250_000
SECONDS_LIMIT = 600


def split(corpus):
    return ([np.asarray(corpus[name][:2 * len(corpus[name]) // 3], dtype=np.int64) for name in NAMES],
            [np.asarray(corpus[name][2 * len(corpus[name]) // 3:], dtype=np.int64) for name in NAMES])


def layout(segments):
    grams = windows(segments)
    counts = np.bincount(np.concatenate(segments), minlength=83).astype(np.int64)
    affected = np.zeros((83, len(grams)), dtype=np.int64)
    sizes = np.zeros(83, dtype=np.int64)
    for glyph in range(83):
        indices = np.flatnonzero(np.any(grams == glyph, axis=1))
        sizes[glyph] = len(indices)
        affected[glyph, :len(indices)] = indices
    return grams, counts, affected, sizes


@njit
def gram_score(key, gram, table, size):
    return table[((key[gram[0]] * size + key[gram[1]]) * size + key[gram[2]]) * size + key[gram[3]]]


@njit
def trial_delta(key, first, second, new_letter, glyph_counts, letter_counts, grams,
                affected, affected_sizes, quad, mono, size, scores, marks, stamp, touched, trial_scores):
    """Temporarily update key; caller commits counts/cache or restores the key."""
    old_letter = key[first]
    mass = glyph_counts[first]
    if second >= 0:
        mass -= glyph_counts[second]
    prior_delta = (mono[old_letter, letter_counts[old_letter] - mass]
                   + mono[new_letter, letter_counts[new_letter] + mass]
                   - mono[old_letter, letter_counts[old_letter]]
                   - mono[new_letter, letter_counts[new_letter]])
    key[first] = new_letter
    if second >= 0:
        key[second] = old_letter
    length = 0
    for item in range(affected_sizes[first]):
        index = affected[first, item]
        marks[index] = stamp
        touched[length] = index
        length += 1
    if second >= 0:
        for item in range(affected_sizes[second]):
            index = affected[second, item]
            if marks[index] != stamp:
                marks[index] = stamp
                touched[length] = index
                length += 1
    delta = prior_delta
    for item in range(length):
        index = touched[item]
        value = gram_score(key, grams[index], quad, size)
        trial_scores[item] = value
        delta += value - scores[index]
    return delta, length, mass


@njit
def anneal(grams, glyph_counts, affected, affected_sizes, quad, mono, probabilities, steps, seed):
    np.random.seed(seed)
    size = len(probabilities)
    cumulative = np.cumsum(probabilities)
    key = np.zeros(83, dtype=np.int64)
    letter_counts = np.zeros(size, dtype=np.int64)
    for glyph in range(83):
        key[glyph] = min(np.searchsorted(cumulative, np.random.random()), size - 1)
        letter_counts[key[glyph]] += glyph_counts[glyph]
    scores = np.empty(len(grams), dtype=np.float64)
    total = 0.0
    for index in range(len(grams)):
        scores[index] = gram_score(key, grams[index], quad, size)
        total += scores[index]
    for letter in range(size):
        total += mono[letter, letter_counts[letter]]
    best = total
    best_key = key.copy()
    touched = np.empty(len(grams), dtype=np.int64)
    trial_scores = np.empty(len(grams), dtype=np.float64)
    marks = np.zeros(len(grams), dtype=np.int64)
    accepted = 0
    for step in range(steps):
        first = np.random.randint(83)
        old_letter = key[first]
        second = -1
        if np.random.random() < 0.8:
            new_letter = np.random.randint(size)
        else:
            second = np.random.randint(83)
            new_letter = key[second]
        if new_letter == old_letter:
            continue
        delta, length, mass = trial_delta(
            key, first, second, new_letter, glyph_counts, letter_counts, grams,
            affected, affected_sizes, quad, mono, size, scores, marks, step + 1, touched, trial_scores)
        temperature = 15.0 * math.exp(math.log(0.5 / 15.0) * step / max(steps - 1, 1))
        if delta >= 0.0 or np.random.random() < math.exp(delta / temperature):
            accepted += 1
            letter_counts[old_letter] -= mass
            letter_counts[new_letter] += mass
            for item in range(length):
                scores[touched[item]] = trial_scores[item]
            total += delta
            if total > best:
                best = total
                best_key = key.copy()
        else:
            key[first] = old_letter
            if second >= 0:
                key[second] = new_letter
    return best, best_key, accepted


def fit(corpus, model, seed):
    training, _ = split(corpus)
    grams, counts, affected, affected_sizes = layout(training)
    mono = monogram_table(sum(map(len, training)), model['unigrams'])
    started = time.monotonic()
    best, selected = -math.inf, None
    restarts = []
    for restart in range(RESTARTS):
        if time.monotonic() - started >= SECONDS_LIMIT:
            return {'status': 'UNKNOWN_TIMEOUT', 'completed_restarts': restarts}
        score, key, accepted = anneal(grams, counts, affected, affected_sizes, model['quad_scores'],
                                     mono, model['unigrams'], PROPOSALS, seed + restart)
        decoded = [key[sequence] for sequence in training]
        recomputed = score_segments(decoded, model)
        assert math.isclose(score, recomputed['total'], abs_tol=1e-6)
        restarts.append({'seed': seed + restart, 'score': recomputed['total'], 'accepted': int(accepted),
                         'proposals': PROPOSALS})
        if score > best:
            best, selected = score, key.copy()
    key = selected.tolist()
    return {'status': 'HEURISTIC_CANDIDATE', 'mapping': key, 'key_sha256': digest(key),
            'restart_selection': 'highest training objective only', 'restarts': restarts,
            'training_score': score_segments([selected[sequence] for sequence in training], model),
            'glyphs_absent_from_training': np.flatnonzero(counts == 0).tolist(),
            'seconds': round(time.monotonic() - started, 6)}


def evaluate(fitted, corpus, model):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        return fitted
    # Evaluation is called only AFTER training selection returns a frozen key.
    key = np.array(fitted['mapping'], dtype=np.int64)
    training, suffix = split(corpus)
    decoded_training = [key[sequence] for sequence in training]
    decoded_suffix = [key[sequence] for sequence in suffix]
    result = dict(fitted)
    result['suffix_score'] = score_segments(decoded_suffix, model)
    result['frozen_text'] = {name: ''.join(model['alphabet'][key[x]] for x in corpus[name]) for name in NAMES}
    result['training_text'] = {name: ''.join(model['alphabet'][x] for x in seq)
                               for name, seq in zip(NAMES, decoded_training)}
    result['suffix_text'] = {name: ''.join(model['alphabet'][x] for x in seq)
                            for name, seq in zip(NAMES, decoded_suffix)}
    result['constant_baselines'] = {
        'training_best': max(score_segments([np.full(len(seq), letter) for seq in training], model)['total']
                             for letter in range(model['size'])),
        'suffix_best': max(score_segments([np.full(len(seq), letter) for seq in suffix], model)['total']
                           for letter in range(model['size']))}
    return result


def chunks(values, lengths):
    result, start = {}, 0
    for name in NAMES:
        result[name] = np.asarray(values[start:start + lengths[name]], dtype=np.int64).tolist()
        start += lengths[name]
    assert start == 1036
    return result


def sanity(model, lengths, seed):
    reserved = model['values'][7 * len(model['values']) // 10:8 * len(model['values']) // 10]
    data = chunks(reserved[:1036], lengths)
    segments = [np.array(data[name]) for name in NAMES]
    true = score_segments(segments, model)
    constant = [score_segments([np.full(lengths[name], letter) for name in NAMES], model)['total']
                for letter in range(model['size'])]
    rng = np.random.default_rng(seed)
    random_score = score_segments([rng.choice(model['size'], lengths[name], p=model['unigrams'])
                                   for name in NAMES], model)
    return {'passed': true['total'] > max(max(constant), random_score['total']),
            'reserved_text_score': true, 'constant_scores': constant,
            'independent_unigram_score': random_score}


def plant(model, lengths, index, seed):
    reserved = model['values'][8 * len(model['values']) // 10:]
    plain = chunks(reserved[3000 * index:3000 * index + 1036], lengths)
    all_values = [value for name in NAMES for value in plain[name]]
    frequencies = np.bincount(all_values, minlength=model['size'])
    groups = np.array([int(count > 0) for count in frequencies], dtype=np.int64)
    for name in NAMES:
        for a, b in zip(plain[name], plain[name][1:]):
            if a == b:
                groups[a] = 2
    while np.sum(groups) < 83:
        choices = [i for i in range(model['size']) if groups[i] < frequencies[i]]
        selected = max(choices, key=lambda i: (frequencies[i] / (groups[i] + 1), -i))
        groups[selected] += 1
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    mapping, pools, start = [-1] * 83, [], 0
    for letter, size in enumerate(groups.tolist()):
        pool = labels[start:start + size]
        pools.append(pool)
        for glyph in pool:
            mapping[glyph] = letter
        start += size
    assert start == 83 and min(mapping) >= 0
    for attempt in range(100):
        cipher = {}
        for name in NAMES:
            output = []
            for letter in plain[name]:
                choices = [glyph for glyph in pools[letter] if not output or glyph != output[-1]]
                output.append(rng.choice(choices))
            cipher[name] = output
        if len({x for seq in cipher.values() for x in seq}) == 83:
            validate(cipher)
            assert not any(a == b for seq in cipher.values() for a, b in zip(seq, seq[1:]))
            return cipher, plain, mapping, attempt + 1
    raise RuntimeError('carrier full-alphabet recovery gate failed after 100 attempts')


def accuracies(fitted, cipher, plain):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        return {'training': 0.0, 'suffix': 0.0}
    mapping = fitted['mapping']
    counts = {'training': [0, 0], 'suffix': [0, 0]}
    for name in NAMES:
        split_at = 2 * len(cipher[name]) // 3
        for position, glyph in enumerate(cipher[name]):
            label = 'training' if position < split_at else 'suffix'
            counts[label][0] += int(mapping[glyph] == plain[name][position])
            counts[label][1] += 1
    return {name: correct / total for name, (correct, total) in counts.items()}


def control(corpus, seed):
    rng = random.Random(seed)
    fixed = set(corpus['E1'][1:25]) | {66, 5}
    movable = [i for i in range(83) if i not in fixed]
    output = {}
    for name in NAMES:
        mapping = list(range(83))
        for old, new in zip(movable, rng.sample(movable, len(movable))):
            mapping[old] = new
        output[name] = [mapping[x] for x in corpus[name]]
    validate(output)
    return output


def main():
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    receipt = json.loads((HERE / 'resources/receipt.json').read_text(encoding='utf-8'))
    for language, item in receipt['resources'].items():
        assert file_hash(HERE / 'resources' / (language + '.txt')) == item['sha256']
    output = ROOT / 'results/homophonic_language.json'
    report = {'schema': 'eyes-static-homophonic-language-v1', 'seed': SEED,
        'coordinates': 'zero-based, header-inclusive, half-open', 'total_symbols_loaded': 1036,
        'lengths': lengths, 'versions': {'numpy': np.__version__, 'numba': numba.__version__},
        'budget': {'restarts': RESTARTS, 'proposals_per_restart': PROPOSALS, 'seconds_per_fit': SECONDS_LIMIT},
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'language.py',
            HERE / 'PROTOCOL.md', HERE / 'resources/receipt.json', HERE / 'resources/en.txt', HERE / 'resources/fi.txt')},
        'limitations': ['Languages, alphabets, spaces and static homophony are hypotheses, not established facts.',
            'Fitter uses raw glyph labels, no legacy operation IDs or cribs.',
            'All real target cells were previously inspected; prefix/suffix check is retrospective.',
            'Heuristic failure and gate failure are UNKNOWN, never a cipher/language exclusion.',
            'A static decipherment does not uniquely recover reversible carrier/encryption mechanics.',
            'Per-panel renaming controls preserve repeated contexts/openings, not all cross-panel literal matches.'],
        'modes': {}, 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    # Compile once on a synthetic 8-cell fixture; no target fit or evaluation.
    warm = [np.arange(8, dtype=np.int64)]
    model = build_model(MODES[0])
    grams, counts, affected, sizes = layout(warm)
    anneal(grams, counts, affected, sizes, model['quad_scores'],
           monogram_table(8, model['unigrams']), model['unigrams'], 16, SEED)
    for mode_index, mode in enumerate(MODES):
        seed = SEED + 10_000 * mode_index
        model = build_model(mode)
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        info = {'alphabet': model['alphabet'], 'model_sha256': model['model_sha256'],
                'mapping_cost_bits': 83 * math.log2(model['size']),
                'sanity': sanity(model, lengths, seed), 'recovery': [], 'admitted': False}
        report['modes'][mode] = info
        save()
        if not info['sanity']['passed']:
            info['gate_failure'] = 'degenerate language objective'
            print(mode, 'objective gate FAILED', flush=True)
            save()
            continue
        all_pass = True
        for index in range(2):
            synthetic, plain, key, attempts = plant(model, lengths, index, seed + 100 + index)
            fitted = evaluate(fit(synthetic, model, seed + 100 + index), synthetic, model)
            accuracy = accuracies(fitted, synthetic, plain)
            passed = (min(accuracy.values()) >= 0.90 and fitted['status'] == 'HEURISTIC_CANDIDATE'
                      and fitted['training_score']['total'] > fitted['constant_baselines']['training_best']
                      and fitted['suffix_score']['total'] > fitted['constant_baselines']['suffix_best'])
            info['recovery'].append({'seed': seed + 100 + index, 'accuracy': accuracy, 'passed': passed,
                'synthetic_sha256': digest(synthetic), 'plaintext_sha256': digest(plain),
                'planted_mapping': key, 'planted_key_sha256': digest(key), 'carrier_attempts': attempts,
                'fit': fitted})
            all_pass &= passed
            save()
            print(mode, 'plant', index, accuracy, 'passed=', passed, flush=True)
        if not all_pass:
            info['gate_failure'] = 'planted plaintext/mapping recovery below frozen threshold'
            save()
            continue
        info['admitted'] = True
        info['real'] = evaluate(fit(corpus, model, seed + 300), corpus, model)
        save()
        print(mode, 'real fit complete', flush=True)
        info['controls'] = []
        for index in range(8):
            data = control(corpus, seed + 400 + index)
            fitted = evaluate(fit(data, model, seed + 500 + index), data, model)
            info['controls'].append(dict(fitted, corpus_sha256=digest(data)))
            save()
            print(mode, 'control', index, 'complete', flush=True)
    report['run_status'] = 'finished; independent audit pending'
    save()
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
