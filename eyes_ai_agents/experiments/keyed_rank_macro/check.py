"""Independent actual-deck/Counter audit; no optimizer imports."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.keyed_rank.check import (
    ScalarModel, MODES, NAMES, LENGTHS, digest, file_hash, same_scores,
    regenerate, verify_fit, codes_from_cards, cards_from_codes, control,
)

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026102713


def verify_restarts(fitted, raw, model, seed):
    if fitted['status'] != 'HEURISTIC_CANDIDATE':
        assert fitted['status'] == 'UNKNOWN_TIMEOUT'
        return {'status': 'UNKNOWN_TIMEOUT_RETAINED'}
    verified = verify_fit(fitted, raw, model)
    selected, best = None, -math.inf
    totals = [0] * 5
    accepts = [0] * 5
    for index, entry in enumerate(fitted['restarts']):
        assert entry['seed'] == seed + index
        assert sum(entry['proposal_types']) == entry['proposals'] == 1000000
        assert len(entry['acceptance_types']) == len(entry['proposal_types']) == 5
        for kind, (attempts, accepted) in enumerate(zip(entry['proposal_types'], entry['acceptance_types'])):
            assert isinstance(attempts, int) and 0 <= accepted <= attempts
            totals[kind] += attempts
            accepts[kind] += accepted
        key = entry['key']
        assert sorted(key['initial_deck']) == list(range(83))
        assert len(key['mapping']) == 83 and all(0 <= x < len(model.alphabet) for x in key['mapping'])
        assert digest(key) == entry['key_sha256']
        coded = codes_from_cards(raw, key['initial_deck'])
        assert cards_from_codes(coded, key['initial_deck']) == raw
        text = [''.join(model.alphabet[key['mapping'][rank]] for rank in coded[name][:2 * len(coded[name]) // 3])
                for name in NAMES]
        actual = model.score(text)['total']
        assert math.isclose(actual, entry['score'], abs_tol=1e-6)
        if actual > best:
            best, selected = actual, key
    assert selected == {'initial_deck': fitted['initial_deck'], 'mapping': fitted['mapping']}
    verified['proposal_counts'] = totals
    verified['accepted_counts'] = accepts
    verified['all_restart_keys_replayed'] = 16
    return verified


def main():
    path = ROOT / 'results/keyed_rank_macro_finalized.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    assert report['run_status'] == 'FINALIZED_INCOMPLETE_FROZEN_INPUT_UNAVAILABLE'
    for relative, expected in report['finalization']['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    parent = json.loads((ROOT / 'results/keyed_rank_macro.json').read_text(encoding='utf-8'))
    assert parent['run_status'] == 'running'
    assert report['finalization']['new_fits_performed'] == 0
    for mode, info in parent['modes'].items():
        assert info['recovery'] == report['modes'][mode]['recovery'][:len(info['recovery'])]
    assert report['seed'] == SEED
    assert report['budget'] == {'restarts': 16, 'proposals_per_restart': 1000000, 'seconds_per_fit': 600}
    assert report['proposal_type_order'] == ['adjacent_swap', 'transposition', 'insertion', 'map_reassignment', 'map_swap']
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected, relative
    data = json.loads((ROOT / 'data/corpus.json').read_text())
    assert data['schema'] == 'eyes-full-ciphertext-v1'
    corpus = data['full']
    assert tuple(len(corpus[name]) for name in NAMES) == LENGTHS and sum(LENGTHS) == 1036
    assert report['lengths'] == {name: len(corpus[name]) for name in NAMES}
    audit = {'schema': 'eyes-keyed-rank-macro-independent-audit-v1',
        'report_sha256': file_hash(path), 'checker_sha256': file_hash(Path(__file__)),
        'imported_actual_deck_checker_sha256': file_hash(ROOT / 'experiments/keyed_rank/check.py'),
        'imported_scalar_checker_sha256': file_hash(ROOT / 'experiments/homophonic_language/check.py'),
        'modes': {}, 'scope': 'Recovery/fit audit only; does not establish historical key/mechanism/meaning.'}
    complete, unavailable = 0, 0
    for mode_index, mode in enumerate(MODES):
        model, info = ScalarModel(mode), report['modes'][mode]
        seed = SEED + 10000 * mode_index
        assert info['alphabet'] == model.alphabet
        sanity = info.get('sanity')
        reserve = model.text[7 * len(model.text) // 10:8 * len(model.text) // 10][:1036]
        segments, offset = [], 0
        for length in LENGTHS:
            segments.append(reserve[offset:offset + length])
            offset += length
        if sanity is not None:
            same_scores(sanity['reserved_text_score'], model.score(segments))
            for letter, expected in zip(model.alphabet, sanity['constant_scores']):
                assert math.isclose(model.score([letter * length for length in LENGTHS])['total'], expected, abs_tol=1e-7)
            assert sanity['passed']
        verified = {'admitted': info['admitted'], 'recovery': []}
        assert len(info['recovery']) == 2
        for index, entry in enumerate(info['recovery']):
            assert entry['seed'] == seed + 100 + index
            assert entry['resource_reserved_offset'] == 30000 + 3000 * index
            reserve_length = len(model.text) - 8 * len(model.text) // 10
            available = max(0, min(1036, reserve_length - entry['resource_reserved_offset']))
            if entry.get('input_status') == 'UNAVAILABLE_FROZEN_TEXT':
                assert available < 1036 and entry['available_characters'] == available
                assert entry['reserved_characters'] == reserve_length and entry['required_characters'] == 1036
                assert entry['passed'] is None and not entry['gate_evaluated'] and not entry['fit_performed']
                assert 'fit' not in entry and 'planted_key' not in entry
                verified['recovery'].append({'status': 'UNAVAILABLE_FROZEN_TEXT', 'gate_passed': None,
                                             'available_characters': available})
                unavailable += 1
                continue
            assert available == 1036
            raw, ranks, plain, key, attempts = regenerate(model, index + 6, entry['seed'])
            assert digest(raw) == entry['raw_synthetic_sha256'] and digest(ranks) == entry['coded_synthetic_sha256']
            assert digest(plain) == entry['plaintext_sha256']
            assert key == entry['planted_key'] and digest(key) == entry['planted_key_sha256']
            assert attempts == entry['carrier_attempts']
            item = verify_restarts(entry['fit'], raw, model, entry['seed'])
            if entry['fit']['status'] == 'HEURISTIC_CANDIDATE':
                fitted = entry['fit']
                coded = codes_from_cards(raw, fitted['initial_deck'])
                accuracy = {}
                for split in ('training', 'suffix'):
                    good = total = 0
                    for name in NAMES:
                        cut = 2 * len(coded[name]) // 3
                        interval = range(cut) if split == 'training' else range(cut, len(coded[name]))
                        for position in interval:
                            total += 1
                            good += fitted['mapping'][coded[name][position]] == plain[name][position]
                    accuracy[split] = good / total
                assert accuracy == entry['accuracy']
                passed = min(accuracy.values()) >= .9 and item['training_constant_margin'] > 0 and item['suffix_constant_margin'] > 0
                item['accuracy'] = accuracy
            else:
                passed = False
                assert entry['accuracy'] == {'training': 0.0, 'suffix': 0.0}
            assert passed == entry['passed']
            assert not passed, 'finalization claims five completed failed gates'
            item['gate_passed'] = passed
            verified['recovery'].append(item)
            complete += 1
        expected_admission = all(item['gate_passed'] is True for item in verified['recovery'])
        assert expected_admission == info['admitted']
        if expected_admission:
            verified['real'] = verify_restarts(info['real'], corpus, model, seed + 300)
            verified['controls'] = []
            assert len(info['controls']) == 8
            for index, fitted in enumerate(info['controls']):
                raw = control(corpus, SEED + 400 + index)
                assert digest(raw) == fitted['raw_corpus_sha256']
                verified['controls'].append(verify_restarts(fitted, raw, model, seed + 500 + index))
        else:
            assert 'real' not in info and 'controls' not in info
        audit['modes'][mode] = verified
        print(mode, 'full-key/score/budget/gate audit passes; admitted=', expected_admission, flush=True)
    assert complete == 5 and unavailable == 3
    assert report['finalization']['completed_failed_gates'] == complete
    assert len(report['finalization']['unevaluated_input_unavailable_cases']) == unavailable
    audit.update(completed_failed_fits=complete, unavailable_unevaluated_cases=unavailable,
                 independently_replayed_restart_keys=complete * 16, target_fits_present=False)
    output = ROOT / 'results/keyed_rank_macro_audit.json'
    output.write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print('Audit SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
