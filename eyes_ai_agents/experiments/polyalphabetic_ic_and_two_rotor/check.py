import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def direct_ic(data, d, skip_first, shared):
    buckets = {}
    for name, seq in data.items():
        for t in range(1 if skip_first else 0, len(seq)):
            k = (t % d) if shared else (name, t % d)
            buckets.setdefault(k, Counter())[seq[t]] += 1
    num = sum(v * (v - 1) // 2 for c in buckets.values() for v in c.values())
    den = sum(sum(c.values()) * (sum(c.values()) - 1) // 2 for c in buckets.values())
    return round(num / den, 6)


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    ctrls_path = ROOT / 'experiments/short_lag_resync_audit/controls.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']

    for key, path in [
        ('corpus', corpus_path),
        ('n770_controls', ctrls_path),
        ('n771_helper', ROOT / 'experiments/epoch_resync_profile/run.py'),
        ('n775_helper', ROOT / 'experiments/resync_burst_algebra/run.py'),
        ('n777_helper', ROOT / 'experiments/preflattened_epoch_and_periodic/run.py'),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    for mname, skip_f, shared in [
        ('shared_full', False, True),
        ('shared_body', True, True),
        ('per_panel_full', False, False),
        ('per_panel_body', True, False),
    ]:
        curve = res['ic_scans'][mname]['actual_curve_d1_to_60']
        assert len(curve) == 60
        for d in range(1, 61):
            assert abs(curve[d - 1] - direct_ic(corpus, d, skip_f, shared)) < 2e-6

    for mname, mdata in res['two_rotor'].items():
        assert len(mdata['samples']) == 16
        for i, r in enumerate(mdata['samples']):
            assert r['seed'] == 779000 + i
            assert r['lag1'] == 0, f'{mname} seed {r["seed"]} had lag1 != 0'

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'all_ic_curves_checked': True,
        'all_32_two_rotor_lag1_zero': True,
        'meaning': 'Independent verification of N779 periodic IC curves (d=1..60) and two-rotor generative fingerprints.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
