"""N44 frozen mechanics, full zero-top pool, unchanged N34 map fitting."""
import math
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.unknown_top import engine as mechanical
from experiments.witness_letters import model as letters
from experiments.homophonic_language.language import build_model
from experiments.joint_reserve_language.inputs import digest, seed, encode, prefix


def decode_ranks(raw, initial):
    result = {}
    for name, row in raw.items():
        deck, coded = list(initial), []
        for c in row:
            h = deck.index(c)
            coded.append(h)
            deck[0], deck[h] = deck[h], deck[0]
            deck = deck[:1] + deck[-1:] + deck[1:-1]
        result[name] = coded
    return result


def view(raw, H, best, n=83):
    labels = [c for c in range(n) if c != H]
    q, mask = best['q'], best['mask']
    assert sorted(q) == list(range(n - 1))
    initial = [H] + [labels[q.index(p)] for p in range(n - 1)]
    ranks = decode_ranks(raw, initial)
    assert {name: encode(row, initial) for name, row in ranks.items()} == raw
    lookup = [d + 1 for d in mask]
    index = {h: i for i, h in enumerate(lookup)}
    ids = {name: [index.get(h, -1) for h in row] for name, row in ranks.items()}
    training = prefix(ids)
    assert all(c >= 0 for row in training.values() for c in row), 'Not a zero-prefix key'
    seen = sorted({c for row in training.values() for c in row})
    supported = {name: [c in seen for c in row] for name, row in ids.items()}
    return {'top': H, 'q': q, 'mask': mask, 'labels': labels, 'anchor': labels[q.index(0)],
            'initial_deck': initial, 'rank_rows': ranks, 'symbol_rows': ids, 'seen_ids': seen,
            'lookup_by_panel': {name: lookup for name in raw}, 'supported': supported,
            'full_selector_support': sorted({h for row in ranks.values() for h in row}),
            'full_frozen_mask_extension': all(h in index for row in ranks.values() for h in row),
            'raw_sha256': digest(raw), 'symbol_sha256': digest(ids)}


def pool_from_mechanical(raw, fit):
    return [view(raw, b['top'], b['best']) for b in fit['branches'] if b['status'] == 'FITTED' and b['best']['error'] == 0]


def common_mask(pool):
    if not pool:
        return None
    return {name: [all(v['supported'][name][t] for v in pool) for t in range(len(pool[0]['symbol_rows'][name]))]
            for name in pool[0]['symbol_rows']}


def fit_pool(pool, language, case_index, restarts=8, proposals=250000, safety_seconds=600):
    records, begun = [], time.monotonic()
    for v in pool:
        if safety_seconds is not None and time.monotonic() - begun >= safety_seconds:
            break
        fitted = letters.fit(v['symbol_rows'], language, seed('letters', case_index, v['top']), restarts, proposals)
        records.append({'top': v['top'], 'symbol_sha256': digest(v['symbol_rows']), 'fit': fitted})
        if fitted['status'] != 'HEURISTIC_CANDIDATE':
            break
    finished = len(records) == len(pool) and all(r['fit']['status'] == 'HEURISTIC_CANDIDATE' for r in records)
    usable = [i for i, r in enumerate(records) if r['fit']['status'] == 'HEURISTIC_CANDIDATE']
    incumbent = max(usable, key=lambda i: (records[i]['fit']['restarts'][records[i]['fit']['selected_restart']]['training_score'], -records[i]['top'])) if usable else None
    status = 'UNKNOWN_NO_ZERO_CANDIDATE' if not pool else 'FINISHED' if finished else 'UNKNOWN_INCOMPLETE_CANDIDATES'
    return {'status': status, 'case_index': case_index, 'candidate_tops': [v['top'] for v in pool],
            'records': records, 'incumbent_index': incumbent, 'selected_index': incumbent if finished else None,
            'letter_fits': len(records), 'proposals': sum(sum(r['proposals'] for r in e['fit']['restarts']) for e in records),
            'restarts': sum(len(e['fit']['restarts']) for e in records), 'wall_seconds': time.monotonic() - begun}


def render(v, mapping):
    seen = set(v['seen_ids'])
    return {name: ''.join(chr(97 + mapping[c]) if c in seen else '?' for c in row) for name, row in v['symbol_rows'].items()}


def masked_score(v, mapping, language, support, suffix=True):
    counts, markov, indices = Counter(), 0., []
    for name, row in v['symbol_rows'].items():
        cut = 2 * len(row) // 3 if suffix else 0
        for t in range(cut, len(row)):
            if support[name][t]:
                assert row[t] in v['seen_ids']
                counts[mapping[row[t]]] += 1
        for t in range(cut, len(row) - 3):
            if all(support[name][k] for k in range(t, t + 4)):
                a, b, c, d = (mapping[row[k]] for k in range(t, t + 4))
                markov += float(language['quad_scores'][((a * 26 + b) * 26 + c) * 26 + d])
                indices.append([name, t])
    length = sum(counts.values())
    kl = sum(n * math.log(n / (length * float(language['unigrams'][c]))) for c, n in counts.items()) if length else 0.
    return {'total': markov - kl if length else None, 'markov': markov, 'monogram_prior': -kl,
            'chars': length, 'windows': len(indices), 'window_indices': indices,
            'per_character': (markov - kl) / length if length else None}


def evaluate_pool(pool, fitted, language, support=None):
    if fitted['status'] != 'FINISHED':
        return None
    at = fitted['selected_index']
    v, entry = pool[at], fitted['records'][at]
    assert v['top'] == entry['top']
    mapping = entry['fit']['mapping']
    own = v['supported']
    compare = support if support is not None else common_mask(pool)
    return {'selected_top': v['top'], 'selected_view_index': at, 'mapping_sha256': digest(mapping),
            'frozen_text': render(v, mapping), 'own_supported': own, 'comparison_supported': compare,
            'own_suffix_score': masked_score(v, mapping, language, own),
            'comparison_suffix_score': masked_score(v, mapping, language, compare),
            'full_selector_count': len(v['full_selector_support']), 'full_frozen_mask_extension': v['full_frozen_mask_extension'],
            'unknown_cells': sum(not good for row in own.values() for good in row)}


def prepare_case(raw, case_index):
    mechanism = mechanical.fit(prefix(raw), seed('mechanical', case_index))
    pool = pool_from_mechanical(raw, mechanism) if mechanism['status'] == 'FINISHED' else []
    return {'case_index': case_index, 'mechanical': mechanism, 'pool': pool, 'common_supported': common_mask(pool)}


def finish_case(prepared, language):
    mechanism, pool, case_index = prepared['mechanical'], prepared['pool'], prepared['case_index']
    maps = fit_pool(pool, language, case_index) if mechanism['status'] == 'FINISHED' else None
    evaluated = evaluate_pool(pool, maps, language, prepared['common_supported']) if maps else None
    return {**prepared, 'letter_pool': maps,
            'evaluation': evaluated, 'status': maps['status'] if maps else mechanism['status']}


def fit_case(raw, language, case_index):
    return finish_case(prepare_case(raw, case_index), language)


def diagnose(p, case):
    result = {'full_recovery_gate_passed': False}
    if case['evaluation'] is None:
        return result
    at = case['letter_pool']['selected_index']
    v = case['pool'][at]
    trueH, initial = p['initial'][0], p['initial']
    correct_top = v['top'] == trueH
    true_q = [(initial.index(c) - 1 - (initial.index(v['anchor']) - 1)) % 82 for c in v['labels']] if correct_top else None
    exact = correct_top and v['q'] == true_q
    text = case['evaluation']['frozen_text']
    hits, totals = [0, 0], [0, 0]
    membership = 0
    for name, plain in p['plain'].items():
        cut = 2 * len(plain) // 3
        for t, letter in enumerate(plain):
            side = int(t >= cut)
            totals[side] += 1
            hits[side] += text[name][t] == chr(97 + letter)
            if side:
                membership += v['symbol_rows'][name][t] >= 0
    result.update({'correct_top': correct_top, 'exact_reserve_q': exact,
                   'q_agreement_if_correct_top': sum(a == b for a, b in zip(v['q'], true_q)) if correct_top else None,
                   'training_hits': hits[0], 'training_total': totals[0], 'suffix_hits': hits[1], 'suffix_total': totals[1],
                   'training_accuracy': hits[0] / totals[0], 'suffix_accuracy': hits[1] / totals[1],
                   'suffix_mask_hits': membership, 'suffix_mask_membership': membership / totals[1]})
    result['full_recovery_gate_passed'] = case['status'] == 'FINISHED' and exact and 10 * membership >= 9 * totals[1] and all(10 * h >= 9 * n for h, n in zip(hits, totals))
    return result


def language_model():
    value = build_model('en_letters')
    assert value['model_sha256'] == '9c1d7dd7a1940577214f599c1739480704e170f4383e36df09b2c881c92baad0'
    return value
