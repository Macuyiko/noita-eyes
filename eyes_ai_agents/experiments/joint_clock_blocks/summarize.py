"""Read-only summaries of frozen N70 results, no fitting or reselection."""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    result = json.loads((ROOT / 'results/joint_clock_blocks.json').read_text())
    print('status', result['status'], 'positive_gate', result.get('all_positive_gates_pass'))
    totals = {'fit_bytes': 0, 'input_bytes': 0, 'fixture_bytes': 0, 'worker_plus_checks_seconds': 0.0,
              'assignment_calls': 0, 'phase_enumerations': 0}
    for entry in result['tests']:
        fit = json.loads(gzip.decompress((ROOT / entry['fit']).read_bytes()))
        selected = fit['restarts'][fit['selected_restart']]['best']
        print(json.dumps({'index': entry['index'], 'kind': entry['kind'], 'accuracy': entry['accuracy'],
                          'selected_restart': fit['selected_restart'], 'LM': selected['LM'], 'D': selected['D'],
                          'mismatches': selected['mismatches'], 'fixed_score': selected['fixed_score'],
                          'given_truth_LM_after_selection': entry['given_truth_LM_after_selection'],
                          'best_restart_mismatch_range': [min(r['best']['mismatches'] for r in fit['restarts']),
                                                          max(r['best']['mismatches'] for r in fit['restarts'])]}))
        for field, total in (('fit', 'fit_bytes'), ('worker_input', 'input_bytes'), ('fixture', 'fixture_bytes')):
            totals[total] += (ROOT / entry[field]).stat().st_size
        for field in ('assignment_calls', 'phase_enumerations'):
            totals[field] += fit[field]
        totals['worker_plus_checks_seconds'] += entry['worker_plus_checks_seconds']
    print(json.dumps(totals))


if __name__ == '__main__':
    main()
