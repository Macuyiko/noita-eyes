"""Read-only model diagnostic of the original short replay disagreement."""
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.tag_clock import engine as e, inputs as inp, check as c, run as r


def main():
    path = ROOT / 'results/tag_clock_short_replay_diagnostic.json'
    assert not path.exists()
    diagnostics = []
    for i in range(16):
        training, rows, _, _, _ = c.score_fixture(i)
        quad, p, _ = inp.model(np.array(training), 5)
        d = r.grid_data(rows, quad, p, [inp.seed('short_start', i, j) for j in range(2)],
                        [inp.seed('short_fit', i, j) for j in range(2)], 200)
        fit = e.fit(d['prefix_codes'], d['prefix_lengths'], quad, p, d['start_seeds'], d['fit_seeds'], 200)
        for j, actual in enumerate(fit['restarts']):
            expected = c.short_replay(d, j)
            mismatches = {field: {'producer': actual[field], 'checker': expected[field]}
                          for field in ('best_key', 'final_key', 'best_step', 'accepted', 'schedule_checksum64')
                          if actual[field] != expected[field]}
            row = {'fixture': i, 'restart': j, 'mismatches': mismatches,
                   'producer_best_literal_score': c.score_key(rows, actual['best_key'], quad, p),
                   'checker_best_literal_score': c.score_key(rows, expected['best_key'], quad, p),
                   'producer_final_literal_score': c.score_key(rows, actual['final_key'], quad, p),
                   'checker_final_literal_score': c.score_key(rows, expected['final_key'], quad, p)}
            diagnostics.append(row)
            if mismatches:
                print(json.dumps(row), flush=True)
    path.write_text(json.dumps({'status': 'ORIGINAL_SHORT_REPLAY_DIAGNOSTIC_NOT_FULL_FIT', 'cases': diagnostics,
                                'hashes': {f'experiments/tag_clock/{name}': inp.sha(Path(__file__).parent / name)
                                           for name in ('engine.py', 'check.py', 'inputs.py', 'run.py', 'diagnose_short.py')}}, indent=2) + '\n')
    print('Diagnostic', inp.sha(path), flush=True)


if __name__ == '__main__':
    main()
