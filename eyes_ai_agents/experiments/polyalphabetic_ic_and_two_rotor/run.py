import hashlib
import importlib.util
import json
import random
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS_PATH = ROOT / 'data/corpus.json'
N770_CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
N771_HELPER = ROOT / 'experiments/epoch_resync_profile/run.py'
N775_HELPER = ROOT / 'experiments/resync_burst_algebra/run.py'
N777_HELPER = ROOT / 'experiments/preflattened_epoch_and_periodic/run.py'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'

for mod_name, hpath in [('n771_mod', N771_HELPER), ('n775_mod', N775_HELPER), ('n777_mod', N777_HELPER)]:
    sp = importlib.util.spec_from_file_location(mod_name, hpath)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    globals()[mod_name] = mod


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def periodic_ic(data, d, skip_first=False, shared_across_panels=True):
    cols = {}
    for name, seq in data.items():
        start = 1 if skip_first else 0
        for t in range(start, len(seq)):
            key = (t % d) if shared_across_panels else (name, t % d)
            cols.setdefault(key, []).append(seq[t])
    num = 0
    den = 0
    for arr in cols.values():
        n = len(arr)
        if n < 2:
            continue
        c = Counter(arr)
        num += sum(v * (v - 1) // 2 for v in c.values())
        den += n * (n - 1) // 2
    return (num / den) if den else 0.0


def scan_ic_curve(data, max_d=60, skip_first=False, shared=True):
    return [round(periodic_ic(data, d, skip_first=skip_first, shared_across_panels=shared), 6) for d in range(1, max_d + 1)]


def encrypt_two_rotor_37(pt_dict, rng, trigger_period=38):
    _, pools = n771_mod.build_homophone_pools(rng)
    g = list(range(83))
    rng.shuffle(g)
    # Build powers g^t[x]
    g_pow = [list(range(83))]
    for _ in range(1, 140):
        prev = g_pow[-1]
        g_pow.append([g[x] for x in prev])
    L_step = list(range(83))
    rng.shuffle(L_step)

    ct = {}
    for name, seq in pt_dict.items():
        L_cur = list(range(83))
        out = [rng.randrange(83)]
        cnt = 0
        for t in range(1, len(seq)):
            ch = seq[t]
            cands = pools[ch]
            gp = g_pow[t]
            sym = L_cur[gp[cands[0]]]
            if sym == out[-1]:
                sym = L_cur[gp[cands[1]]]
            out.append(sym)
            cnt += 1
            if ch == '5' or cnt >= trigger_period:
                cnt = 0
                L_cur = [L_step[x] for x in L_cur]
        ct[name] = out
    return ct


def encrypt_two_rotor_83tok(tok_dict, rng, trigger_period=38):
    g = list(range(83))
    rng.shuffle(g)
    g_pow = [list(range(83))]
    for _ in range(1, 140):
        prev = g_pow[-1]
        g_pow.append([g[x] for x in prev])
    L_step = list(range(83))
    rng.shuffle(L_step)
    alt = list(range(83))
    rng.shuffle(alt)

    ct = {}
    for name, seq in tok_dict.items():
        L_cur = list(range(83))
        out = [rng.randrange(83)]
        cnt = 0
        for t in range(1, len(seq)):
            tok = seq[t]
            gp = g_pow[t]
            sym = L_cur[gp[tok]]
            if sym == out[-1]:
                sym = L_cur[gp[alt[tok]]]
                if sym == out[-1]:
                    sym = (sym + 1) % 83
            out.append(sym)
            cnt += 1
            if tok == 35 or cnt >= trigger_period:
                cnt = 0
                L_cur = [L_step[x] for x in L_cur]
        ct[name] = out
    return ct


def run_calibration():
    rng = random.Random(779999)
    pt = n771_mod.make_synthetic_plaintext(rng)
    # 1. Non-homophonic d=17 periodic
    tabs = []
    for _ in range(17):
        p = list(range(83))
        rng.shuffle(p)
        tabs.append(p)
    chars = {ch: i for i, ch in enumerate('abcdefghijklmnopqrstuvwxyz0123456789 ')}
    c17 = {n: [tabs[t % 17][chars[ch]] for t, ch in enumerate(seq)] for n, seq in pt.items()}
    ic17 = periodic_ic(c17, 17, skip_first=False, shared_across_panels=True)
    ic16 = periodic_ic(c17, 16, skip_first=False, shared_across_panels=True)
    assert ic17 > 0.08 and ic17 > 2.5 * ic16

    # 2. Homophonic d=22 periodic (F2)
    c22 = n777_mod.encrypt_F2(pt, rng, 22)
    ic22 = periodic_ic(c22, 22, skip_first=True, shared_across_panels=True)
    ic21 = periodic_ic(c22, 21, skip_first=True, shared_across_panels=True)
    assert ic22 > 0.05 and ic22 > 2.0 * ic21
    return {'cal_d17_ic': round(ic17, 6), 'cal_d16_ic': round(ic16, 6), 'cal_d22_ic': round(ic22, 6), 'cal_d21_ic': round(ic21, 6)}


def main():
    t0 = time.monotonic()
    cal = run_calibration()

    raw = CORPUS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']
    ctrls = json.loads(N770_CONTROLS_PATH.read_text(encoding='utf-8'))

    modes = [
        ('shared_full', False, True),
        ('shared_body', True, True),
        ('per_panel_full', False, False),
        ('per_panel_body', True, False),
    ]
    ic_scans = {}
    for mname, skip_f, shared in modes:
        actual_curve = scan_ic_curve(c, max_d=60, skip_first=skip_f, shared=shared)
        ctrl_curves = [scan_ic_curve(r['full'], max_d=60, skip_first=skip_f, shared=shared) for r in ctrls]
        ctrl_max_per_d = [max(cc[idx] for cc in ctrl_curves) for idx in range(60)]
        beats_all_ctrls = [
            {'d': idx + 1, 'actual': actual_curve[idx], 'ctrl_max': ctrl_max_per_d[idx]}
            for idx in range(1, 60)  # d=2..60
            if actual_curve[idx] > ctrl_max_per_d[idx]
        ]
        best_idx = max(range(1, 60), key=lambda idx: actual_curve[idx])
        ctrl_global_max = max(max(cc[1:]) for cc in ctrl_curves)
        ic_scans[mname] = {
            'actual_curve_d1_to_60': actual_curve,
            'actual_max_d2_to_60': {'d': best_idx + 1, 'ic': actual_curve[best_idx]},
            'ctrl_global_max_d2_to_60': ctrl_global_max,
            'd_exceeding_all_32_controls': beats_all_ctrls,
        }

    seeds = list(range(779000, 779016))
    two_rotor = {
        'TwoRotor_37_k1': n777_mod.evaluate_model('TR37', encrypt_two_rotor_37, n771_mod.make_synthetic_plaintext, seeds),
        'TwoRotor_83tok_k1': n777_mod.evaluate_model('TR83', encrypt_two_rotor_83tok, n777_mod.make_83_token_panels, seeds),
    }

    result = {
        'schema': 'n779-polyalphabetic-ic-and-two-rotor-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'calibration': cal,
        'ic_scans': ic_scans,
        'two_rotor': two_rotor,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(CORPUS_PATH),
            'n770_controls': sha(N770_CONTROLS_PATH),
            'n771_helper': sha(N771_HELPER),
            'n775_helper': sha(N775_HELPER),
            'n777_helper': sha(N777_HELPER),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'calibration': cal,
        'ic_summary': {
            k: {
                'actual_max_d2_60': v['actual_max_d2_to_60'],
                'ctrl_global_max': v['ctrl_global_max_d2_to_60'],
                'd_beating_all_32': v['d_exceeding_all_32_controls'],
            }
            for k, v in ic_scans.items()
        },
        'two_rotor_summary': {
            k: {f: v2 for f, v2 in v.items() if f != 'samples'}
            for k, v in two_rotor.items()
        },
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
