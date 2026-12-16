"""No-refit full-key objective and order-distance diagnosis for N08."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.keyed_rank.check import regenerate, ScalarModel, MODES, NAMES, digest, file_hash, same_scores


def main():
    path = ROOT / 'results/keyed_rank.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    for relative, expected in report['hashes'].items():
        assert file_hash(ROOT / relative) == expected
    result = {'schema': 'eyes-full-key-oracle-landscape-v1', 'post_evaluation': True, 'fitting_performed': False,
        'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'): file_hash(p) for p in (
            path, Path(__file__), HERE / 'check.py', HERE / 'DIAGNOSTIC_PROTOCOL.md',
            ROOT / 'experiments/homophonic_language/check.py')}, 'modes': {},
        'scope': 'Frozen synthetic-key objective diagnosis only; original gates remain failed, no Noita key search.'}
    for mode in MODES:
        model, rows = ScalarModel(mode), []
        for index, entry in enumerate(report['modes'][mode]['recovery']):
            raw, ranks, plain, key, attempts = regenerate(model, index, entry['seed'])
            assert digest(raw) == entry['raw_synthetic_sha256'] and digest(ranks) == entry['coded_synthetic_sha256']
            assert digest(plain) == entry['plaintext_sha256'] and key == entry['planted_key']
            assert digest(key) == entry['planted_key_sha256'] and attempts == entry['carrier_attempts']
            text = {name: ''.join(model.alphabet[x] for x in plain[name]) for name in NAMES}
            splits = {'training': [text[name][:2 * len(text[name]) // 3] for name in NAMES],
                      'suffix': [text[name][2 * len(text[name]) // 3:] for name in NAMES]}
            fitted = entry['fit']
            if fitted['status'] != 'HEURISTIC_CANDIDATE':
                rows.append({'plant': index, 'status': fitted['status']})
                continue
            selected_rank = {card: i for i, card in enumerate(fitted['initial_deck'])}
            truth = key['initial_deck']
            inversions = sum(selected_rank[truth[i]] > selected_rank[truth[j]] for i in range(83) for j in range(i + 1, 83))
            scores = {}
            for split, sections in splits.items():
                true_score = model.score(sections)
                frozen_text = fitted['training_text'] if split == 'training' else fitted['suffix_text']
                candidate = model.score([frozen_text[name] for name in NAMES])
                same_scores(candidate, fitted[split + '_score'])
                scores[split] = {'true_score': true_score, 'frozen_score': candidate,
                                'true_minus_frozen': true_score['total'] - candidate['total']}
            coverage = {}
            for name in NAMES:
                seen, first = set(), []
                for position, card in enumerate(raw[name]):
                    if card not in seen:
                        first.append(position)
                    seen.add(card)
                coverage[name] = {'first_occurrence_positions': first, 'full_symbols': len(raw[name]),
                                  'repeated_positions': len(raw[name]) - len(first)}
            rows.append({'plant': index, 'gate_still_failed': not entry['passed'], 'scores': scores,
                         'initial_order_kendall_inversions': inversions, 'possible_card_pairs': 3403,
                         'first_repeat_coverage': coverage})
            print(mode, index, {split: round(value['true_minus_frozen'], 3) for split, value in scores.items()},
                  'order inversions', inversions)
        result['modes'][mode] = rows
    output = ROOT / 'results/keyed_rank_diagnostic.json'
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Diagnostic SHA256:', file_hash(output))


if __name__ == '__main__':
    main()
