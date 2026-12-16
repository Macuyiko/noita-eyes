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
        ('n775_helper', ROOT / 'experiments/resync_burst_algebra/run.py'),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    assert len(res['models']) == 4
    for mname, mdata in res['models'].items():
        rows = mdata['samples']
        assert len(rows) == 16
        for i, r in enumerate(rows):
            assert r['seed'] == 777000 + i
            assert r['lag1'] == 0, f'{mname} seed {r["seed"]} had lag1 != 0'
        assert mdata['count_R_ge_7'] == sum(1 for r in rows if r['max_R'] >= 7)
        assert mdata['e1_w1_37_50_exact_count'] == sum(1 for r in rows if r['e1_w1_37_50_exact'])
        assert mdata['e4_e5_25_28_exact_count'] == sum(1 for r in rows if r['e4_e5_25_28_exact'])

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'all_64_lag1_zero': True,
        'summary': {
            k: {
                'mean_ic_34': v['mean_ic_34'],
                'count_R_ge_7': v['count_R_ge_7'],
                'e1_w1_37_50_exact_count': v['e1_w1_37_50_exact_count'],
            }
            for k, v in res['models'].items()
        },
        'meaning': 'Independent verification of N777 F1/F2/F3 generative fingerprints.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
