"""Joint initial-order / rank-letter annealing with exact local mechanics."""
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numba
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'experiments/homophonic_language'))
from eyes import NAMES, load_corpus, validate
from language import MODES, build_model, digest, file_hash, score_segments, monogram_table
from experiments.homophonic_language.run import (
    chunks, sanity, control, evaluate as evaluate_mapping, accuracies as mapping_accuracies,
)

SEED = 2026102707
RESTARTS = 16
PROPOSALS = 1_000_000
SECONDS_LIMIT = 600


def layout(segments):
    lengths = np.array([len(seq) for seq in segments], dtype=np.int64)
    starts = np.concatenate((np.zeros(1, dtype=np.int64), np.cumsum(lengths)[:-1]))
    raw = np.concatenate([np.asarray(seq, dtype=np.int64) for seq in segments])
    first = np.full((len(segments), 83), -1, dtype=np.int64)
    windows = []
    for panel, (start, length) in enumerate(zip(starts, lengths)):
        for offset in range(length):
            card = raw[start + offset]
            if first[panel, card] == -1:
                first[panel, card] = start + offset
        windows.extend([list(range(start + offset, start + offset + 4)) for offset in range(length - 3)])
    windows = np.array(windows, dtype=np.int64).reshape(-1, 4)
    position_windows = np.full((len(raw), 4), -1, dtype=np.int64)
    position_sizes = np.zeros(len(raw), dtype=np.int64)
    for index, positions in enumerate(windows):
        for position in positions:
            position_windows[position, position_sizes[position]] = index
            position_sizes[position] += 1
    return raw, starts, lengths, first, windows, position_windows, position_sizes


@njit
def initial_codes(raw, starts, lengths, initial):
    codes = np.empty(len(raw), dtype=np.int64)
    for panel in range(len(starts)):
        positions = np.empty(83, dtype=np.int64)
        for rank in range(83):
            positions[initial[rank]] = rank
        for offset in range(lengths[panel]):
            index = starts[panel] + offset
            card = raw[index]
            rank = positions[card]
            codes[index] = rank
            for label in range(83):
                if positions[label] < rank:
                    positions[label] += 1
            positions[card] = 0
    return codes


@njit
def membership(codes):
    members = np.empty((83, len(codes)), dtype=np.int64)
    counts = np.zeros(83, dtype=np.int64)
    slots = np.empty(len(codes), dtype=np.int64)
    for position in range(len(codes)):
        code = codes[position]
        slots[position] = counts[code]
        members[code, counts[code]] = position
        counts[code] += 1
    return members, counts, slots


@njit
def commit_code_changes(codes, members, counts, slots, changed, new_codes, length):
    for item in range(length):
        position = changed[item]
        old, new = codes[position], new_codes[item]
        last = members[old, counts[old] - 1]
        old_slot = slots[position]
        members[old, old_slot] = last
        slots[last] = old_slot
        counts[old] -= 1
        slots[position] = counts[new]
        members[new, counts[new]] = position
        counts[new] += 1
        codes[position] = new


@njit
def adjacent_changes(initial, at, first, codes, mapping, changed, new_codes, new_letters):
    a, b = initial[at], initial[at + 1]
    length = 0
    for panel in range(len(first)):
        left, right = first[panel, a], first[panel, b]
        if left >= 0 and (right < 0 or left < right):
            position, step = left, 1
        elif right >= 0 and (left < 0 or right < left):
            position, step = right, -1
        else:
            continue
        changed[length] = position
        new_codes[length] = codes[position] + step
        new_letters[length] = mapping[new_codes[length]]
        length += 1
    return length


@njit
def window_score(plain, positions, quad, size):
    return quad[((plain[positions[0]] * size + plain[positions[1]]) * size
                  + plain[positions[2]]) * size + plain[positions[3]]]


@njit
def trial_plain(plain, changed, new_letters, length, old_letters, letter_counts, letter_delta,
                windows, position_windows, position_sizes, quad, mono, size,
                scores, marks, stamp, touched, trial_scores):
    letter_delta[:] = 0
    for item in range(length):
        position = changed[item]
        old = plain[position]
        new = new_letters[item]
        old_letters[item] = old
        plain[position] = new
        letter_delta[old] -= 1
        letter_delta[new] += 1
    delta = 0.0
    for letter in range(size):
        if letter_delta[letter]:
            delta += (mono[letter, letter_counts[letter] + letter_delta[letter]]
                      - mono[letter, letter_counts[letter]])
    used = 0
    for item in range(length):
        if old_letters[item] == new_letters[item]:
            continue
        position = changed[item]
        for entry in range(position_sizes[position]):
            index = position_windows[position, entry]
            if marks[index] != stamp:
                marks[index] = stamp
                touched[used] = index
                used += 1
    for item in range(used):
        index = touched[item]
        score = window_score(plain, windows[index], quad, size)
        trial_scores[item] = score
        delta += score - scores[index]
    return delta, used


@njit
def anneal(raw, starts, lengths, first, windows, position_windows, position_sizes,
           quad, mono, probabilities, steps, seed, random_initial):
    np.random.seed(seed)
    size = len(probabilities)
    initial = np.arange(83, dtype=np.int64)
    if random_initial:
        np.random.shuffle(initial)
    cumulative = np.cumsum(probabilities)
    mapping = np.empty(83, dtype=np.int64)
    for code in range(83):
        mapping[code] = min(np.searchsorted(cumulative, np.random.random()), size - 1)
    codes = initial_codes(raw, starts, lengths, initial)
    members, code_counts, slots = membership(codes)
    plain = mapping[codes]
    letter_counts = np.zeros(size, dtype=np.int64)
    for letter in plain:
        letter_counts[letter] += 1
    scores = np.empty(len(windows), dtype=np.float64)
    total = 0.0
    for index in range(len(windows)):
        scores[index] = window_score(plain, windows[index], quad, size)
        total += scores[index]
    for letter in range(size):
        total += mono[letter, letter_counts[letter]]
    best, best_initial, best_mapping = total, initial.copy(), mapping.copy()
    changed = np.empty(len(raw), dtype=np.int64)
    new_codes = np.empty(len(raw), dtype=np.int64)
    new_letters = np.empty(len(raw), dtype=np.int64)
    old_letters = np.empty(len(raw), dtype=np.int64)
    letter_delta = np.zeros(size, dtype=np.int64)
    touched = np.empty(len(windows), dtype=np.int64)
    trial_scores = np.empty(len(windows), dtype=np.float64)
    marks = np.zeros(len(windows), dtype=np.int64)
    accepted_q, accepted_f = 0, 0
    for step in range(steps):
        q_move = np.random.random() < 0.45
        if q_move:
            at = np.random.randint(82)
            length = adjacent_changes(initial, at, first, codes, mapping, changed, new_codes, new_letters)
            rank, other, new_letter = 0, -1, 0
        else:
            rank = np.random.randint(83)
            other = -1
            old_letter = mapping[rank]
            if np.random.random() < 0.8:
                new_letter = np.random.randint(size)
            else:
                other = np.random.randint(83)
                new_letter = mapping[other]
            if new_letter == old_letter:
                continue
            length = 0
            for item in range(code_counts[rank]):
                changed[length] = members[rank, item]
                new_letters[length] = new_letter
                length += 1
            if other >= 0:
                for item in range(code_counts[other]):
                    changed[length] = members[other, item]
                    new_letters[length] = old_letter
                    length += 1
        delta, used = trial_plain(plain, changed, new_letters, length, old_letters,
            letter_counts, letter_delta, windows, position_windows, position_sizes,
            quad, mono, size, scores, marks, step + 1, touched, trial_scores)
        temperature = 15.0 * math.exp(math.log(0.5 / 15.0) * step / max(steps - 1, 1))
        if delta >= 0.0 or np.random.random() < math.exp(delta / temperature):
            letter_counts += letter_delta
            for item in range(used):
                scores[touched[item]] = trial_scores[item]
            if q_move:
                initial[at], initial[at + 1] = initial[at + 1], initial[at]
                commit_code_changes(codes, members, code_counts, slots, changed, new_codes, length)
                accepted_q += 1
            else:
                mapping[rank] = new_letter
                if other >= 0:
                    mapping[other] = old_letter
                accepted_f += 1
            total += delta
            if total > best:
                best, best_initial, best_mapping = total, initial.copy(), mapping.copy()
        else:
            for item in range(length):
                plain[changed[item]] = old_letters[item]
    return best, best_initial, best_mapping, accepted_q, accepted_f


def derive(corpus, initial):
    segments = [np.array(corpus[name], dtype=np.int64) for name in NAMES]
    lengths = np.array(list(map(len, segments)), dtype=np.int64)
    starts = np.concatenate((np.zeros(1, dtype=np.int64), np.cumsum(lengths)[:-1]))
    codes = initial_codes(np.concatenate(segments), starts, lengths, np.array(initial, dtype=np.int64))
    return {name: codes[start:start + length].tolist() for name, start, length in zip(NAMES, starts, lengths)}


def fit(corpus, model, seed):
    segments = [np.array(corpus[name][:2 * len(corpus[name]) // 3], dtype=np.int64) for name in NAMES]
    arrays = layout(segments)
    mono = monogram_table(sum(map(len, segments)), model['unigrams'])
    started, best, selected = time.monotonic(), -math.inf, None
    restarts = []
    for restart in range(RESTARTS):
        if time.monotonic() - started >= SECONDS_LIMIT:
            return {'status': 'UNKNOWN_TIMEOUT', 'completed_restarts': restarts}
        score, initial, mapping, q_accepts, f_accepts = anneal(
            *arrays, model['quad_scores'], mono, model['unigrams'], PROPOSALS, seed + restart, restart != 0)
        codes = initial_codes(arrays[0], arrays[1], arrays[2], initial)
        decoded = [mapping[codes[start:start + length]] for start, length in zip(arrays[1], arrays[2])]
        recomputed = score_segments(decoded, model)
        assert math.isclose(score, recomputed['total'], abs_tol=1e-6), (score, recomputed)
        restarts.append({'seed': seed + restart, 'proposals': PROPOSALS,
                         'initialization': 'random' if restart else 'numeric',
                         'score': recomputed['total'], 'accepted_Q': int(q_accepts), 'accepted_F': int(f_accepts)})
        if score > best:
            best, selected = score, (initial.copy(), mapping.copy())
    initial, mapping = selected
    key = {'initial_deck': initial.tolist(), 'mapping': mapping.tolist()}
    codes = initial_codes(arrays[0], arrays[1], arrays[2], initial)
    decoded = [mapping[codes[start:start + length]] for start, length in zip(arrays[1], arrays[2])]
    return dict(key, status='HEURISTIC_CANDIDATE', key_sha256=digest(key), mapping_sha256=digest(key['mapping']),
                restarts=restarts, restart_selection='highest training objective only',
                training_score=score_segments(decoded, model), seconds=round(time.monotonic() - started, 6))


def evaluate(fitted, corpus, model):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        return fitted
    coded = derive(corpus, fitted['initial_deck'])
    result = evaluate_mapping(fitted, coded, model)
    result['derived_codes_sha256'] = digest(coded)
    return result


def encode(codes, initial):
    deck, output = list(initial), []
    for rank in codes:
        card = deck.pop(rank)
        output.append(card)
        deck.insert(0, card)
    return output


def plant(model, lengths, index, seed):
    reserved = model['values'][8 * len(model['values']) // 10:]
    plain = chunks(reserved[12000 + 3000 * index:12000 + 3000 * index + 1036], lengths)
    frequencies = Counter(x for row in plain.values() for x in row)
    groups = [int(frequencies[i] > 0) for i in range(model['size'])]
    while sum(groups) < 82:
        choices = [i for i in range(model['size']) if groups[i] < frequencies[i]]
        selected = max(choices, key=lambda i: (frequencies[i] / (groups[i] + 1), -i))
        groups[selected] += 1
    rng = random.Random(seed)
    ranks = list(range(1, 83))
    rng.shuffle(ranks)
    pools, mapping, offset = [], [0] * 83, 0
    for letter, count in enumerate(groups):
        pool = ranks[offset:offset + count]
        pools.append(pool)
        for rank in pool:
            mapping[rank] = letter
        offset += count
    initial = rng.sample(range(83), 83)
    for attempt in range(100):
        coded = {name: [rng.choice(pools[letter]) for letter in plain[name]] for name in NAMES}
        raw = {name: encode(coded[name], initial) for name in NAMES}
        if len({x for row in coded.values() for x in row}) == 82 and len({x for row in raw.values() for x in row}) == 83:
            validate(raw)
            assert not any(a == b for row in raw.values() for a, b in zip(row, row[1:]))
            assert derive(raw, initial) == coded
            return raw, coded, plain, {'initial_deck': initial, 'mapping': mapping}, attempt + 1
    raise RuntimeError('synthetic carrier full-alphabet limit')


def main():
    corpus = load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    dependency = ROOT / 'experiments/homophonic_language'
    receipt_path = dependency / 'resources/receipt.json'
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    output = ROOT / 'results/keyed_rank.json'
    report = {'schema': 'eyes-joint-keyed-endpoint-rank-v1', 'seed': SEED,
        'coordinates': 'zero-based, header-inclusive, half-open', 'total_symbols_loaded': 1036,
        'lengths': lengths, 'versions': {'numpy': np.__version__, 'numba': numba.__version__},
        'budget': {'restarts': RESTARTS, 'proposals_per_restart': PROPOSALS, 'seconds_per_fit': SECONDS_LIMIT},
        'initial_deck_cost_bits': math.lgamma(84) / math.log(2), 'alphabet_selection_bits': 2,
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'PROTOCOL.md',
            dependency / 'run.py', dependency / 'language.py', receipt_path,
            dependency / 'resources/en.txt', dependency / 'resources/fi.txt')},
        'limitations': ['Keyed endpoint-rank dynamics and character languages are hypotheses, not Noita facts.',
            'Fresh random-deck calibration is mandatory before real fitting; failed gates are UNKNOWN.',
            'All real cells were previously inspected; suffix validation is retrospective.',
            'Carrier choices and historical authorship remain unidentified even with a readable map.',
            'Heuristic failure never excludes a cipher/language family.'], 'modes': {}, 'run_status': 'running'}

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    models = {mode: build_model(mode) for mode in MODES}
    warm = layout([np.arange(8, dtype=np.int64)])
    first_model = models[MODES[0]]
    anneal(*warm, first_model['quad_scores'], monogram_table(8, first_model['unigrams']),
           first_model['unigrams'], 16, SEED, False)
    controls = [control(corpus, SEED + 400 + i) for i in range(8)]
    for mode_index, mode in enumerate(MODES):
        seed, model = SEED + 10_000 * mode_index, models[mode]
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        info = {'alphabet': model['alphabet'], 'model_sha256': model['model_sha256'],
                'mapping_cost_bits': 83 * math.log2(model['size']), 'sanity': sanity(model, lengths, seed),
                'recovery': [], 'admitted': False}
        report['modes'][mode] = info
        save()
        if not info['sanity']['passed']:
            info['gate_failure'] = 'degenerate language objective'
            save()
            continue
        passed = True
        for index in range(2):
            raw, coded, plain, key, attempts = plant(model, lengths, index, seed + 100 + index)
            fitted = evaluate(fit(raw, model, seed + 100 + index), raw, model)
            recovered_codes = derive(raw, fitted['initial_deck']) if fitted['status'] == 'HEURISTIC_CANDIDATE' else coded
            accuracy = mapping_accuracies(fitted, recovered_codes, plain)
            good = (min(accuracy.values()) >= 0.90 and fitted['status'] == 'HEURISTIC_CANDIDATE'
                and fitted['training_score']['total'] > fitted['constant_baselines']['training_best']
                and fitted['suffix_score']['total'] > fitted['constant_baselines']['suffix_best'])
            info['recovery'].append({'seed': seed + 100 + index, 'accuracy': accuracy, 'passed': good,
                'raw_synthetic_sha256': digest(raw), 'coded_synthetic_sha256': digest(coded),
                'plaintext_sha256': digest(plain), 'planted_key': key, 'planted_key_sha256': digest(key),
                'carrier_attempts': attempts, 'fit': fitted})
            passed &= good
            save()
            print(mode, 'plant', index, accuracy, 'passed=', good, 'seconds=', fitted.get('seconds'), flush=True)
        if not passed:
            info['gate_failure'] = 'random-initial-deck planted recovery below frozen threshold'
            save()
            continue
        info['admitted'] = True
        info['real'] = evaluate(fit(corpus, model, seed + 300), corpus, model)
        info['controls'] = []
        save()
        for index, data in enumerate(controls):
            fitted = evaluate(fit(data, model, seed + 500 + index), data, model)
            info['controls'].append(dict(fitted, raw_corpus_sha256=digest(data)))
            save()
        print(mode, 'real and controls complete', flush=True)
    report['run_status'] = 'finished; independent audit pending'
    save()
    print('Result:', output.relative_to(ROOT), 'sha256=' + file_hash(output), flush=True)


if __name__ == '__main__':
    main()
