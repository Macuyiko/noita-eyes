"""Post-evaluation frozen-map oracle comparison; no fitting/target search."""
import json
import math
from collections import Counter
from pathlib import Path

from check import ScalarLanguage, NAMES, MODES, plant, actual_repeat_codes, partitions, sha

ROOT = Path(__file__).resolve().parents[2]


def kl(letters, probabilities):
    counts = Counter(letters)
    size = len(letters)
    return sum(count / size * math.log(count / (size * probabilities[letter])) for letter, count in counts.items())


def main():
    path = ROOT / 'results/repeat_rank_language.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    output = {'schema': 'eyes-post-evaluation-repeat-rank-oracle-diagnostic-v1',
              'post_evaluation': True, 'fitting_performed': False,
              'hashes': {'results/repeat_rank_language.json': sha(path),
                         'experiments/repeat_rank_language/check.py': sha(Path(__file__).with_name('check.py')),
                         'experiments/repeat_rank_language/diagnose.py': sha(Path(__file__)),
                         'experiments/repeat_rank_language/DIAGNOSTIC_PROTOCOL.md': sha(Path(__file__).with_name('DIAGNOSTIC_PROTOCOL.md'))},
              'modes': {}, 'scope': 'Oracle failure diagnosis only; all N13 gates remain failed and no Noita fit occurs.'}
    for mode in MODES:
        language = ScalarLanguage(mode)
        diagnostics = []
        for index, stored in enumerate(report['modes'][mode]['recoveries']):
            raw, _, plain, key, _ = plant(language, report['lengths'], index, stored['seed'])
            assert key == stored['planted_key']
            masked = actual_repeat_codes(raw, key['initial_deck'])
            true_mapping = key['mapping'].copy()
            true_mapping[0] = language.size
            info = {'plant': index, 'original_gate_passed': stored['passed'], 'splits': {}}
            for split, segments in zip(('training', 'suffix'), partitions(masked)):
                truth = language.score(segments, true_mapping)
                frozen = stored['scores'][split]
                all_letters, repeat_letters = [], []
                for name in NAMES:
                    cut = 2 * len(masked[name]) // 3
                    positions = range(cut) if split == 'training' else range(cut, len(masked[name]))
                    for position in positions:
                        all_letters.append(plain[name][position])
                        if masked[name][position]:
                            repeat_letters.append(plain[name][position])
                info['splits'][split] = {'true_map_score': truth, 'frozen_candidate_score': frozen,
                    'frozen_minus_true_score': frozen['total'] - truth['total'],
                    'true_map_beats_best_constant': truth['total'] > stored['best_constant_scores'][split],
                    'all_position_true_letters_kl_to_resource': kl(all_letters, language.probabilities),
                    'repeat_position_true_letters_kl_to_resource': kl(repeat_letters, language.probabilities),
                    'all_true_letter_histogram': dict(sorted(Counter(all_letters).items())),
                    'repeat_true_letter_histogram': dict(sorted(Counter(repeat_letters).items()))}
            diagnostics.append(info)
            print(mode, index, {split: round(data['frozen_minus_true_score'], 3) for split, data in info['splits'].items()})
        output['modes'][mode] = diagnostics
    destination = ROOT / 'results/repeat_rank_language_diagnostic.json'
    destination.write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
    print('Diagnostic SHA256:', sha(destination))


if __name__ == '__main__':
    main()
