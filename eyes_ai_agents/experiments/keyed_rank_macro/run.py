"""N08 model/score/budget with exact long-range initial-deck proposals."""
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
from experiments.keyed_rank import run as old

NAMES, MODES = old.NAMES, old.MODES
SEED = 2026102713
RESTARTS, PROPOSALS, SECONDS_LIMIT = 16, 1_000_000, 600


@njit
def crossed_pair(a, b, first, delta, marks, stamp, touched, used):
    for panel in range(len(first)):
        left, right = first[panel, a], first[panel, b]
        if left >= 0 and (right < 0 or left < right):
            position, step = left, 1
        elif right >= 0 and (left < 0 or right < left):
            position, step = right, -1
        else:
            continue
        if marks[position] != stamp:
            marks[position] = stamp
            delta[position] = 0
            touched[used] = position
            used += 1
        delta[position] += step
    return used


@njit
def macro_changes(initial, kind, i, j, first, codes, mapping,
                  changed, new_codes, new_letters, delta, marks, stamp, touched):
    used = 0
    # kind0 adjacent swap; kind1 arbitrary transposition; kind2 insertion.
    if kind < 2:
        if i > j:
            i, j = j, i
        a, b = initial[i], initial[j]
        used = crossed_pair(a, b, first, delta, marks, stamp, touched, used)
        for slot in range(i + 1, j):
            x = initial[slot]
            used = crossed_pair(a, x, first, delta, marks, stamp, touched, used)
            used = crossed_pair(x, b, first, delta, marks, stamp, touched, used)
    elif i < j:
        for slot in range(i + 1, j + 1):
            used = crossed_pair(initial[i], initial[slot], first, delta, marks, stamp, touched, used)
    else:
        for slot in range(j, i):
            used = crossed_pair(initial[slot], initial[i], first, delta, marks, stamp, touched, used)
    length = 0
    for item in range(used):
        position = touched[item]
        if delta[position]:
            changed[length] = position
            new_codes[length] = codes[position] + delta[position]
            new_letters[length] = mapping[new_codes[length]]
            length += 1
    return length


@njit
def commit_deck(initial, kind, i, j):
    if kind < 2:
        initial[i], initial[j] = initial[j], initial[i]
    else:
        card = initial[i]
        if i < j:
            for slot in range(i, j):
                initial[slot] = initial[slot + 1]
        else:
            for slot in range(i, j, -1):
                initial[slot] = initial[slot - 1]
        initial[j] = card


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
    codes = old.initial_codes(raw, starts, lengths, initial)
    members, counts, slots = old.membership(codes)
    plain = mapping[codes]
    letter_counts = np.zeros(size, dtype=np.int64)
    for letter in plain:
        letter_counts[letter] += 1
    scores = np.empty(len(windows), dtype=float)
    total = 0.0
    for index in range(len(windows)):
        scores[index] = old.window_score(plain, windows[index], quad, size)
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
    trial_scores = np.empty(len(windows), dtype=float)
    window_marks = np.zeros(len(windows), dtype=np.int64)
    code_delta = np.zeros(len(raw), dtype=np.int64)
    code_marks = np.zeros(len(raw), dtype=np.int64)
    code_touched = np.empty(len(raw), dtype=np.int64)
    proposed, accepted = np.zeros(5, dtype=np.int64), np.zeros(5, dtype=np.int64)
    for step in range(steps):
        q_move = np.random.random() < 0.45
        if q_move:
            kind = np.random.randint(3)
            if kind == 0:
                i = np.random.randint(82)
                j = i + 1
            else:
                i = np.random.randint(83)
                j = np.random.randint(82)
                if j >= i:
                    j += 1
            proposed[kind] += 1
            length = macro_changes(initial, kind, i, j, first, codes, mapping,
                changed, new_codes, new_letters, code_delta, code_marks, step + 1, code_touched)
            rank, other, new_letter = 0, -1, 0
            counter = kind
        else:
            rank = np.random.randint(83)
            other = -1
            old_letter = mapping[rank]
            if np.random.random() < 0.8:
                new_letter = np.random.randint(size)
                counter = 3
            else:
                other = np.random.randint(83)
                new_letter = mapping[other]
                counter = 4
            proposed[counter] += 1
            if new_letter == old_letter:
                continue
            length = 0
            for item in range(counts[rank]):
                changed[length] = members[rank, item]
                new_letters[length] = new_letter
                length += 1
            if other >= 0:
                for item in range(counts[other]):
                    changed[length] = members[other, item]
                    new_letters[length] = old_letter
                    length += 1
        delta, used = old.trial_plain(plain, changed, new_letters, length, old_letters,
            letter_counts, letter_delta, windows, position_windows, position_sizes,
            quad, mono, size, scores, window_marks, step + 1, touched, trial_scores)
        temperature = 15 * math.exp(math.log(0.5 / 15) * step / max(steps - 1, 1))
        if delta >= 0 or np.random.random() < math.exp(delta / temperature):
            letter_counts += letter_delta
            for item in range(used):
                scores[touched[item]] = trial_scores[item]
            if q_move:
                commit_deck(initial, kind, i, j)
                old.commit_code_changes(codes, members, counts, slots, changed, new_codes, length)
            else:
                mapping[rank] = new_letter
                if other >= 0:
                    mapping[other] = old_letter
            accepted[counter] += 1
            total += delta
            if total > best:
                best, best_initial, best_mapping = total, initial.copy(), mapping.copy()
        else:
            for item in range(length):
                plain[changed[item]] = old_letters[item]
    return best, best_initial, best_mapping, proposed, accepted


def fit(corpus, model, seed):
    segments = [np.asarray(corpus[name][:2 * len(corpus[name]) // 3], dtype=np.int64) for name in NAMES]
    arrays = old.layout(segments)
    mono = old.monogram_table(sum(map(len, segments)), model['unigrams'])
    started, best, selected, restarts = time.monotonic(), -math.inf, None, []
    for restart in range(RESTARTS):
        if time.monotonic() - started >= SECONDS_LIMIT:
            return {'status': 'UNKNOWN_TIMEOUT', 'completed_restarts': restarts}
        total, initial, mapping, proposed, accepted = anneal(*arrays, model['quad_scores'], mono,
            model['unigrams'], PROPOSALS, seed + restart, restart != 0)
        codes = old.initial_codes(arrays[0], arrays[1], arrays[2], initial)
        decoded = [mapping[codes[start:start + length]] for start, length in zip(arrays[1], arrays[2])]
        actual = old.score_segments(decoded, model)
        assert math.isclose(total, actual['total'], abs_tol=1e-6)
        assert int(proposed.sum()) == PROPOSALS
        key = {'initial_deck': initial.tolist(), 'mapping': mapping.tolist()}
        restarts.append({'seed': seed + restart, 'proposals': PROPOSALS,
            'initialization': 'random' if restart else 'numeric', 'score': actual['total'],
            'proposal_types': proposed.tolist(), 'acceptance_types': accepted.tolist(),
            'key': key, 'key_sha256': old.digest(key)})
        if total > best:
            best, selected = total, key
    selected_codes = old.initial_codes(arrays[0], arrays[1], arrays[2], np.array(selected['initial_deck'], dtype=np.int64))
    decoded = [np.array(selected['mapping'])[selected_codes[start:start + length]]
               for start, length in zip(arrays[1], arrays[2])]
    return dict(selected, status='HEURISTIC_CANDIDATE', key_sha256=old.digest(selected),
        mapping_sha256=old.digest(selected['mapping']), restarts=restarts,
        restart_selection='highest training objective only',
        training_score=old.score_segments(decoded, model),
        seconds=round(time.monotonic() - started, 6))


def main():
    corpus = old.load_corpus()
    lengths = {name: len(corpus[name]) for name in NAMES}
    assert sum(lengths.values()) == 1036
    dependency = ROOT / 'experiments/homophonic_language'
    receipt_path = dependency / 'resources/receipt.json'
    receipt = json.loads(receipt_path.read_text())
    report = {'schema': 'eyes-keyed-rank-macro-recovery-v1', 'seed': SEED,
        'coordinates': 'zero-based, header-inclusive, half-open', 'lengths': lengths,
        'budget': {'restarts': RESTARTS, 'proposals_per_restart': PROPOSALS, 'seconds_per_fit': SECONDS_LIMIT},
        'proposal_type_order': ['adjacent_swap', 'transposition', 'insertion', 'map_reassignment', 'map_swap'],
        'versions': {'numpy': np.__version__, 'numba': numba.__version__},
        'hashes': {str(path.relative_to(ROOT)).replace('\\', '/'): old.file_hash(path) for path in (
            ROOT / 'data/corpus.json', ROOT / 'eyes.py', Path(__file__), HERE / 'PROTOCOL.md', HERE / 'test_engine.py',
            ROOT / 'experiments/keyed_rank/run.py', ROOT / 'results/keyed_rank_diagnostic.json',
            dependency / 'run.py', dependency / 'language.py', receipt_path,
            dependency / 'resources/en.txt', dependency / 'resources/fi.txt')},
        'modes': {}, 'run_status': 'running',
        'limitations': ['Same N08 model/objective/budget; only long-range initial-deck proposal mixture changes.',
            'Fresh planted recovery before target/control fitting; failures/timeouts are UNKNOWN, not exclusions.',
            'Previously inspected target; retrospective suffixes, not an untouched historical holdout.',
            'No recovered historical key/mechanism or plaintext is implied by calibration or score.']}
    output = ROOT / 'results/keyed_rank_macro.json'

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    model = old.build_model(MODES[0])
    warm = old.layout([np.arange(8, dtype=np.int64)])
    anneal(*warm, model['quad_scores'], old.monogram_table(8, model['unigrams']), model['unigrams'], 16, SEED, False)
    for mode_index, mode in enumerate(MODES):
        seed, model = SEED + 10000 * mode_index, old.build_model(mode)
        assert model['model_sha256'] == receipt['modes'][mode]['model_sha256']
        info = {'alphabet': model['alphabet'], 'model_sha256': model['model_sha256'],
            'key_cost_bits': math.lgamma(84) / math.log(2) + 83 * math.log2(model['size']),
            'sanity': old.sanity(model, lengths, seed), 'recovery': [], 'admitted': False}
        report['modes'][mode] = info
        save()
        if not info['sanity']['passed']:
            info['gate_failure'] = 'language sanity gate failed'
            save()
            continue
        for index in range(2):
            raw, ranks, plain, key, attempts = old.plant(model, lengths, index + 6, seed + 100 + index)
            frozen = old.evaluate(fit(raw, model, seed + 100 + index), raw, model)
            coded = old.derive(raw, frozen['initial_deck']) if frozen['status'] == 'HEURISTIC_CANDIDATE' else ranks
            accuracy = old.mapping_accuracies(frozen, coded, plain)
            passed = (frozen['status'] == 'HEURISTIC_CANDIDATE' and min(accuracy.values()) >= .9 and
                      frozen['training_score']['total'] > frozen['constant_baselines']['training_best'] and
                      frozen['suffix_score']['total'] > frozen['constant_baselines']['suffix_best'])
            info['recovery'].append({'seed': seed + 100 + index, 'resource_reserved_offset': 30000 + 3000 * index,
                'passed': passed, 'accuracy': accuracy, 'fit': frozen, 'planted_key': key,
                'planted_key_sha256': old.digest(key), 'raw_synthetic_sha256': old.digest(raw),
                'coded_synthetic_sha256': old.digest(ranks), 'plaintext_sha256': old.digest(plain),
                'carrier_attempts': attempts})
            save()
            print(mode, index, accuracy, 'passed=', passed, 'seconds=', frozen.get('seconds'), flush=True)
        if not all(entry['passed'] for entry in info['recovery']):
            info['gate_failure'] = 'fresh full-key recovery below frozen threshold'
            save()
            continue
        info['admitted'] = True
        info['real'] = old.evaluate(fit(corpus, model, seed + 300), corpus, model)
        info['controls'] = []
        save()
        for index in range(8):
            data = old.control(corpus, SEED + 400 + index)
            fitted = old.evaluate(fit(data, model, seed + 500 + index), data, model)
            info['controls'].append(dict(fitted, raw_corpus_sha256=old.digest(data)))
            save()
    report['run_status'] = 'finished; independent audit pending'
    save()
    print('Report SHA256:', old.file_hash(output), flush=True)


if __name__ == '__main__':
    main()
