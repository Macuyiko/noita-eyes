"""Actual-card/full-score tests for macro proposals, caches and best states."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.keyed_rank_macro import run as engine

old = engine.old


def actual_codes(segments, initial):
    output = []
    for segment in segments:
        deck = list(initial)
        for card in segment:
            rank = deck.index(card)
            output.append(rank)
            deck.remove(card)
            deck.insert(0, card)
    return np.asarray(output, dtype=np.int64)


def main():
    rng = np.random.default_rng(2026102713)
    for mode in engine.MODES:
        model = old.build_model(mode)
        segments = [rng.integers(83, size=length, dtype=np.int64) for length in range(47, 56)]
        arrays = old.layout(segments)
        raw, starts, lengths, first, windows, pw, ps = arrays
        count, size = len(raw), model['size']
        mono = old.monogram_table(count, model['unigrams'])
        initial = rng.permutation(83).astype(np.int64)
        mapping = rng.integers(size, size=83, dtype=np.int64)
        codes = actual_codes(segments, initial)
        assert np.array_equal(codes, old.initial_codes(raw, starts, lengths, initial))
        members, counts, slots = old.membership(codes)
        plain = mapping[codes]
        letter_counts = np.bincount(plain, minlength=size)
        scores = np.array([old.window_score(plain, w, model['quad_scores'], size) for w in windows])
        changed, new_codes, new_letters, old_letters = [np.empty(count, dtype=np.int64) for _ in range(4)]
        code_delta, code_marks = np.zeros(count, dtype=np.int64), np.zeros(count, dtype=np.int64)
        code_touched = np.empty(count, dtype=np.int64)
        marks = np.zeros(len(windows), dtype=np.int64)
        touched = np.empty(len(windows), dtype=np.int64)
        trial_scores = np.empty(len(windows))
        letter_delta = np.empty(size, dtype=np.int64)

        def full_score(values):
            return old.score_segments([values[s:s + n] for s, n in zip(starts, lengths)], model)['total']

        for step in range(1, 513):
            q_move = step % 5 < 3
            proposed_initial, proposed_mapping = initial.copy(), mapping.copy()
            before = full_score(plain)
            if q_move:
                kind = step % 3
                if kind == 0:
                    i = int(rng.integers(82))
                    j = i + 1
                else:
                    i, j = [int(x) for x in rng.choice(83, size=2, replace=False)]
                used = engine.macro_changes(initial, kind, i, j, first, codes, mapping, changed,
                    new_codes, new_letters, code_delta, code_marks, step, code_touched)
                # Independent list manipulation, not commit_deck.
                candidate = initial.tolist()
                if kind < 2:
                    candidate[i], candidate[j] = candidate[j], candidate[i]
                else:
                    candidate.insert(j, candidate.pop(i))
                proposed_initial = np.array(candidate, dtype=np.int64)
                test_commit = initial.copy()
                engine.commit_deck(test_commit, kind, i, j)
                assert np.array_equal(test_commit, proposed_initial)
                trial_codes = codes.copy()
                trial_codes[changed[:used]] = new_codes[:used]
                assert np.array_equal(trial_codes, actual_codes(segments, proposed_initial)), (mode, step, kind, i, j)
                assert len(set(changed[:used])) == used
            else:
                rank = int(rng.integers(83))
                other = int(rng.integers(83)) if step % 2 else -1
                old_letter = int(mapping[rank])
                new_letter = int(mapping[other]) if other >= 0 else int(rng.integers(size))
                if new_letter == old_letter:
                    continue
                positions = members[rank, :counts[rank]].tolist()
                replacements = [new_letter] * len(positions)
                if other >= 0:
                    extra = members[other, :counts[other]].tolist()
                    positions.extend(extra)
                    replacements.extend([old_letter] * len(extra))
                used = len(positions)
                changed[:used], new_letters[:used] = positions, replacements
                proposed_mapping[rank] = new_letter
                if other >= 0:
                    proposed_mapping[other] = old_letter
            delta, window_count = old.trial_plain(plain, changed, new_letters, used, old_letters,
                letter_counts, letter_delta, windows, pw, ps, model['quad_scores'], mono,
                size, scores, marks, step, touched, trial_scores)
            expected_codes = actual_codes(segments, proposed_initial)
            assert np.array_equal(plain, proposed_mapping[expected_codes])
            assert math.isclose(delta, full_score(plain) - before, abs_tol=1e-8)
            if step % 4:
                initial, mapping = proposed_initial, proposed_mapping
                if q_move:
                    old.commit_code_changes(codes, members, counts, slots, changed, new_codes, used)
                letter_counts += letter_delta
                for item in range(window_count):
                    scores[touched[item]] = trial_scores[item]
            else:
                plain[changed[:used]] = old_letters[:used]
            assert np.array_equal(codes, actual_codes(segments, initial))
            assert np.array_equal(plain, mapping[codes])
            assert np.array_equal(counts, np.bincount(codes, minlength=83))
            assert np.array_equal(letter_counts, np.bincount(plain, minlength=size))
            for rank in range(83):
                positions = members[rank, :counts[rank]]
                assert set(positions) == set(np.flatnonzero(codes == rank))
                assert all(slots[position] == slot for slot, position in enumerate(positions))
            assert np.allclose(scores, [old.window_score(plain, w, model['quad_scores'], size) for w in windows])
        total, q, f, proposed, accepted = engine.anneal(*arrays, model['quad_scores'], mono,
            model['unigrams'], 5000, 2026102713, True)
        coded = actual_codes(segments, q)
        assert math.isclose(total, full_score(f[coded]), abs_tol=1e-7)
        assert proposed.sum() == 5000 and np.all(accepted <= proposed)
        print(mode, '512 mixed accepted/rejected macro/map trials and best-state replay pass', flush=True)
    print('PASS: exact crossed-pair deltas, actual deck moves, memberships, language caches and full scores')


if __name__ == '__main__':
    main()
