"""N73 read-only literal result/accounting reporter, no new window selection."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    result = json.loads((ROOT / 'results/quinary_projection.json').read_text())
    actual = result['actual']
    print('tag_counts', actual['tag_counts'])
    print('payload_counts', actual['payload_counts'])
    print('tag3_payload_counts', actual['joint_counts'][3])
    print('adjacency', actual['adjacency'])
    for i in actual['primary_indices']:
        window = actual['windows'][i]
        print('PRIMARY', i, window['window'], 'preserved', window['payload']['isomorphic'])
        print('conflict', json.dumps(window['payload']['conflict']), 'cells', json.dumps(window['payload_conflict_cells']))
    print('all_preserved', actual['preserved_windows'], 'primary_preserved', actual['preserved_primary_windows'])
    print('seconds', result['producer_plus_inline_literal_checks_seconds'])
    print('control_bytes', (ROOT / result['controls_artifact']).stat().st_size)
    print('tiny_bytes', (ROOT / 'results/quinary_projection_tiny.json.gz').stat().st_size)
    print('control_summary', result['control_summary'])


if __name__ == '__main__':
    main()
