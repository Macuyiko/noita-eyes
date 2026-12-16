"""Read-only N69 reporting; no new equations, fits or candidate selection."""
import gzip
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    result = json.loads((ROOT / 'results/clock_linear_coupling.json').read_text())
    pre = json.loads((ROOT / 'results/clock_linear_coupling_preflight.json').read_text())
    print('producer_and_cell_checks_seconds', sum(x['producer_and_independent_cell_check_seconds'] for x in result['cases']))
    print('linear_fixture_statuses', dict(Counter(x['result']['status'] for x in pre['linear_fixtures'])))
    print('clock_fixture_statuses', dict(Counter(x['assessment']['status'] for x in pre['clock_fixtures'])))
    print('clock_oracle_sat_unsat', sum(bool(x['oracle_keys']) for x in pre['clock_fixtures']), sum(not x['oracle_keys'] for x in pre['clock_fixtures']))
    wrong, total_bytes = [], 0
    for entry in result['cases']:
        path = ROOT / entry['artifact']
        total_bytes += path.stat().st_size
        payload = json.loads(gzip.decompress(path.read_bytes()))
        if entry['kind'] != 'given_true':
            wrong.append(payload['prefix']['linear'])
            continue
        stages = {}
        for stage in ('prefix', 'extension'):
            assessment = payload[stage]
            stages[stage] = {'rank': assessment['linear']['rank'],
                             'forced_q': sum(assessment['linear']['forced'][:83]),
                             'forced_s': sum(assessment['linear']['forced'][83:]),
                             'physical_gauges': len(assessment['gauge_pairs']),
                             'q_fillers': assessment['witness']['unidentified_q_fillers'],
                             's_fillers': assessment['witness']['unidentified_s_fillers']}
        print('true', entry['case'], json.dumps(stages), json.dumps(payload['prediction_summary']))
    print('wrong_processed_row_min_max', min(x['processed_rows'] for x in wrong), max(x['processed_rows'] for x in wrong))
    print('wrong_ranks', dict(Counter(x['rank_before_contradiction'] for x in wrong)))
    print('wrong_certificate_terms_min_max', min(len(x['contradiction']) for x in wrong), max(len(x['contradiction']) for x in wrong))
    print('artifact_bytes', total_bytes)


if __name__ == '__main__':
    main()
