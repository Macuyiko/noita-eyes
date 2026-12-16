"""Read-only N75 frozen outcome/key-boundary reporter; no fitting/reselection."""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    path = ROOT / 'results/tag_clock.json'
    result = json.loads(path.read_text())
    print('status', result['status'], 'all_positive_gates_pass', result['all_positive_gates_pass'])
    totals = {'fits': len(result['tests']), 'fit_bytes': 0, 'input_bytes': 0, 'fixture_bytes': 0,
              'worker_plus_checks_seconds': 0.0, 'proposals': result['total_proposals'], 'checkpoints': 0,
              'accepted': 0}
    for entry in result['tests']:
        fit = json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes()))
        evaluation = entry['evaluation']
        print(json.dumps({'index': entry['index'], 'kind': entry['kind'], 'selected_restart': fit['selected_restart'],
                          'prefix_score': fit['prefix_score'], 'suffix_score': evaluation['suffix_score'],
                          'seen_slots': fit['seen_slots'], 'accuracy': evaluation['accuracy'],
                          'candidate_key_sha256': evaluation['candidate_key_sha256']}, ensure_ascii=True))
        for field, total in (('fit', 'fit_bytes'), ('worker_input', 'input_bytes'), ('fixture', 'fixture_bytes')):
            totals[total] += (ROOT / entry[field]).stat().st_size
        totals['worker_plus_checks_seconds'] += entry['worker_plus_checks_seconds']
        totals['checkpoints'] += sum(len(r['checkpoints']) for r in fit['restarts'])
        totals['accepted'] += sum(r['accepted'] for r in fit['restarts'])
        if entry['kind'] == 'positive':
            truth = json.loads(gzip.decompress((ROOT / entry['fixture']).read_bytes()))
            seen = set(fit['seen_slots'])
            print('CALIBRATION_KEY', json.dumps({'index': entry['index'],
                  'matching_all_slots': sum(a == b for a, b in zip(fit['key'], truth['key'])),
                  'matching_seen_slots': sum(fit['key'][c] == truth['key'][c] for c in seen),
                  'seen_count': len(seen), 'unseen_slots': sorted(set(range(25)) - seen),
                  'truth_key_sha256': truth['key_sha256']}))
        if entry['kind'] == 'actual':
            scores = evaluation['constant_suffix_scores']
            best = max(range(25), key=scores.__getitem__)
            print('BEST_CONSTANT_SUFFIX', 'abcdefghiklmnopqrstuvwxyz'[best], scores[best])
            print('FROZEN_ACTUAL_KEY_NOT_IDENTIFIED_HISTORICAL_KEY', fit['key'])
            for name, text in evaluation['rendered_text'].items():
                print('FROZEN_ACTUAL', name, text)
    print('specificity', result['specificity'])
    print(json.dumps(totals))


if __name__ == '__main__':
    main()
