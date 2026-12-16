import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    for key, path in [
        ('n771_helper', ROOT / 'experiments/epoch_resync_profile/run.py'),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    assert len(res['configs']) == 6
    for cname, cfg in res['configs'].items():
        rows = cfg['samples']
        assert len(rows) == 16
        for i, r in enumerate(rows):
            assert r['seed'] == 774000 + i
            assert r['lag1'] == 0, f'{cname} seed {r["seed"]} had lag1 != 0'
        assert cfg['count_R_ge_7'] == sum(1 for r in rows if r['max_R'] >= 7)
        assert cfg['lag2_range'] == [min(r['lag2'] for r in rows), max(r['lag2'] for r in rows)]
        assert cfg['lag3_range'] == [min(r['lag3'] for r in rows), max(r['lag3'] for r in rows)]
        assert cfg['resync_cells_range'] == [min(r['resync_cells'] for r in rows), max(r['resync_cells'] for r in rows)]

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'all_96_lag1_zero': True,
        'summary_R_ge_7': {k: v['count_R_ge_7'] for k, v in res['configs'].items()},
        'summary_resync_max': {k: v['resync_cells_range'][1] for k, v in res['configs'].items()},
        'meaning': 'Independent verification of N774 non-front equivariant deck generative profiles.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
