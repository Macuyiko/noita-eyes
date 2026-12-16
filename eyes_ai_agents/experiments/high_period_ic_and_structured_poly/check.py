import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def direct_per_panel_ic(data, d, skip_first):
    buckets = {}
    for name, seq in data.items():
        for t in range(1 if skip_first else 0, len(seq)):
            buckets.setdefault((name, t % d), Counter())[seq[t]] += 1
    num = sum(v * (v - 1) // 2 for c in buckets.values() for v in c.values())
    den = sum(sum(c.values()) * (sum(c.values()) - 1) // 2 for c in buckets.values())
    return round(num / den, 6) if den else 0.0


def main():
    res = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    corpus_path = ROOT / 'data/corpus.json'
    ctrls_path = ROOT / 'experiments/short_lag_resync_audit/controls.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))['full']

    for key, path in [
        ('corpus', corpus_path),
        ('n770_controls', ctrls_path),
        ('n771_helper', ROOT / 'experiments/epoch_resync_profile/run.py'),
        ('n777_helper', ROOT / 'experiments/preflattened_epoch_and_periodic/run.py'),
        ('n779_helper', ROOT / 'experiments/polyalphabetic_ic_and_two_rotor/run.py'),
        ('plan', HERE / 'PLAN.md'),
        ('run', HERE / 'run.py'),
    ]:
        assert res['hashes'][key] == sha(path), f'hash mismatch {key}'

    for mname, skip_f in [('per_panel_full', False), ('per_panel_body', True)]:
        dmap = res['high_period_ic_scans'][mname]['actual_d61_to_137']
        for d in range(61, 138):
            assert abs(dmap[str(d)] - direct_per_panel_ic(corpus, d, skip_f)) < 2e-6

    for mname, mdata in res['models'].items():
        assert len(mdata['samples']) == 16
        for i, r in enumerate(mdata['samples']):
            assert r['seed'] == 780000 + i
            assert r['lag1'] == 0, f'{mname} seed {r["seed"]} had lag1 != 0'

    audit = {
        'status': 'PASS',
        'result_sha256': sha(HERE / 'result.json'),
        'audit_code_sha256': sha(Path(__file__)),
        'all_high_period_ics_checked': True,
        'all_48_models_lag1_zero': True,
        'meaning': 'Independent verification of N780 d=61..137 column-IC curves and slow-outer two-rotor k=2 fingerprints.',
    }
    (HERE / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
