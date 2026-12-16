"""Read-only N71 accounting and frozen witness-boundary diagnostics."""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def cycles(permutation):
    unseen, lengths = set(range(len(permutation))), []
    while unseen:
        current, count = min(unseen), 0
        while current in unseen:
            unseen.remove(current)
            current = permutation[current]
            count += 1
        lengths.append(count)
    return sorted(lengths)


def main():
    result = json.loads((ROOT / 'results/transition_completion.json').read_text())
    print('seconds', sum(entry['producer_plus_certificate_checks_seconds'] for entry in result['cases']))
    print('artifact_bytes', sum((ROOT / entry['artifact']).stat().st_size for entry in result['cases']))
    print('status_counts', result['status_counts'])
    print('tiny_bytes', (ROOT / 'results/transition_completion_tiny.json.gz').stat().st_size)
    for entry in result['cases']:
        if entry['name'] != 'actual':
            continue
        payload = json.loads(gzip.decompress((ROOT / entry['artifact']).read_bytes()))
        print('actual_distinct_prefix_edges', len(payload['source_edges']))
        print('actual_degree_max_out_in', payload['observed_outdegree_max'], payload['observed_indegree_max'])
        for r in payload['results']:
            first, second = r['permutations'][:2]
            # Fixed first two saved factors, no alternative-factor selection.
            commutes = all(first[second[u]] == second[first[u]] for u in range(83))
            print('actual_cap', r['cap'], 'flow', r['flow_value'], 'required', r['required_flow'],
                  'first_factor_cycles', cycles(first), 'first_two_commute', commutes)


if __name__ == '__main__':
    main()
