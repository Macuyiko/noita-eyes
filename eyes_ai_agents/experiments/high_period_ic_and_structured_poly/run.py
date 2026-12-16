import hashlib
import importlib.util
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS_PATH = ROOT / 'data/corpus.json'
N770_CONTROLS_PATH = ROOT / 'experiments/short_lag_resync_audit/controls.json'
N771_HELPER = ROOT / 'experiments/epoch_resync_profile/run.py'
N777_HELPER = ROOT / 'experiments/preflattened_epoch_and_periodic/run.py'
N779_HELPER = ROOT / 'experiments/polyalphabetic_ic_and_two_rotor/run.py'
CORPUS_SHA = '6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'

for mod_name, hpath in [('n771_mod', N771_HELPER), ('n777_mod', N777_HELPER), ('n779_mod', N779_HELPER)]:
    sp = importlib.util.spec_from_file_location(mod_name, hpath)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    globals()[mod_name] = mod


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scan_high_ic(data, d_min=61, d_max=137, skip_first=False):
    # Only d where at least one panel has length > d + (1 if skip_first else 0)
    return {
        str(d): round(n779_mod.periodic_ic(data, d, skip_first=skip_first, shared_across_panels=False), 6)
        for d in range(d_min, d_max + 1)
    }


def encrypt_two_rotor_37_k2(pt_dict, rng, trigger_period=65, affine_inner=False):
    _, pools = n771_mod.build_homophone_pools(rng)
    if affine_inner:
        a = rng.randrange(1, 83)
        b = rng.randrange(1, 83)
        g = [(a * x + b) % 83 for x in range(83)]
        if g == list(range(83)):
            g = [(x + 1) % 83 for x in range(83)]
    else:
        g = list(range(83))
        rng.shuffle(g)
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
            recent = set(out[-2:])
            picked = next((L_cur[gp[c]] for c in cands if L_cur[gp[c]] not in recent), None)
            if picked is None:
                picked = next((L_cur[gp[c]] for c in cands if L_cur[gp[c]] != out[-1]), L_cur[gp[cands[0]]])
            out.append(picked)
            cnt += 1
            if ch == '5' or cnt >= trigger_period:
                cnt = 0
                L_cur = [L_step[x] for x in L_cur]
        ct[name] = out
    return ct


def encrypt_two_rotor_83tok_k2(tok_dict, rng, trigger_period=65):
    g = list(range(83))
    rng.shuffle(g)
    g_pow = [list(range(83))]
    for _ in range(1, 140):
        prev = g_pow[-1]
        g_pow.append([g[x] for x in prev])
    L_step = list(range(83))
    rng.shuffle(L_step)
    alt1 = list(range(83))
    rng.shuffle(alt1)
    alt2 = list(range(83))
    rng.shuffle(alt2)

    ct = {}
    for name, seq in tok_dict.items():
        L_cur = list(range(83))
        out = [rng.randrange(83)]
        cnt = 0
        for t in range(1, len(seq)):
            tok = seq[t]
            gp = g_pow[t]
            recent = set(out[-2:])
            cands = [L_cur[gp[tok]], L_cur[gp[alt1[tok]]], L_cur[gp[alt2[tok]]]]
            picked = next((s for s in cands if s not in recent), None)
            if picked is None:
                picked = next((s for s in cands if s != out[-1]), (out[-1] + 1) % 83)
            out.append(picked)
            cnt += 1
            if tok == 35 or cnt >= trigger_period:
                cnt = 0
                L_cur = [L_step[x] for x in L_cur]
        ct[name] = out
    return ct


def run_calibration():
    rng = random.Random(780999)
    pt = n771_mod.make_synthetic_plaintext(rng)
    tabs = []
    for _ in range(83):
        p = list(range(83))
        rng.shuffle(p)
        tabs.append(p)
    chars = {ch: i for i, ch in enumerate('abcdefghijklmnopqrstuvwxyz0123456789 ')}
    c83 = {n: [tabs[t % 83][chars[ch]] for t, ch in enumerate(seq)] for n, seq in pt.items()}
    ic83 = n779_mod.periodic_ic(c83, 83, skip_first=False, shared_across_panels=False)
    ic82 = n779_mod.periodic_ic(c83, 82, skip_first=False, shared_across_panels=False)
    assert ic83 > 0.05 and ic82 < 0.025
    return {'cal_per_panel_d83_ic': round(ic83, 6), 'cal_per_panel_d82_ic': round(ic82, 6)}


def main():
    t0 = time.monotonic()
    cal = run_calibration()

    raw = CORPUS_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA
    c = json.loads(raw)['full']
    ctrls = json.loads(N770_CONTROLS_PATH.read_text(encoding='utf-8'))

    high_scans = {}
    for mname, skip_f in [('per_panel_full', False), ('per_panel_body', True)]:
        actual_map = scan_high_ic(c, d_min=61, d_max=137, skip_first=skip_f)
        ctrl_maps = [scan_high_ic(r['full'], d_min=61, d_max=137, skip_first=skip_f) for r in ctrls]
        ctrl_max_by_d = {str(d): max(cm[str(d)] for cm in ctrl_maps) for d in range(61, 138)}
        exceed = [
            {'d': d, 'actual': actual_map[str(d)], 'ctrl_max': ctrl_max_by_d[str(d)]}
            for d in range(61, 138)
            if actual_map[str(d)] > ctrl_max_by_d[str(d)]
        ]
        # Only consider d with >= 100 pairs (d <= 105) for meaningful peak reporting, while storing all 61..137
        best_d = max(range(61, 138), key=lambda d: actual_map[str(d)])
        best_d_105 = max(range(61, 106), key=lambda d: actual_map[str(d)])
        ctrl_max_61_105 = max(max(cm[str(d)] for d in range(61, 106)) for cm in ctrl_maps)
        high_scans[mname] = {
            'actual_d61_to_137': actual_map,
            'actual_d83': actual_map['83'],
            'ctrl_d83_max': ctrl_max_by_d['83'],
            'actual_max_61_105': {'d': best_d_105, 'ic': actual_map[str(best_d_105)]},
            'ctrl_global_max_61_105': ctrl_max_61_105,
            'actual_max_all_61_137': {'d': best_d, 'ic': actual_map[str(best_d)]},
            'd_exceeding_all_32_controls': exceed,
        }

    seeds = list(range(780000, 780016))
    models = {
        'TwoRotor_37_k2_slow': n777_mod.evaluate_model('TR37_k2', lambda pt, rng: encrypt_two_rotor_37_k2(pt, rng, 65, False), n771_mod.make_synthetic_plaintext, seeds),
        'TwoRotor_83tok_k2_slow': n777_mod.evaluate_model('TR83_k2', lambda tok, rng: encrypt_two_rotor_83tok_k2(tok, rng, 65), n777_mod.make_83_token_panels, seeds),
        'AffineInner_37_k2_slow': n777_mod.evaluate_model('AF37_k2', lambda pt, rng: encrypt_two_rotor_37_k2(pt, rng, 65, True), n771_mod.make_synthetic_plaintext, seeds),
    }

    result = {
        'schema': 'n780-high-period-ic-structured-poly-v1',
        'coordinates': 'zero-based, header-inclusive, half-open intervals',
        'calibration': cal,
        'high_period_ic_scans': high_scans,
        'models': models,
        'seconds': round(time.monotonic() - t0, 4),
        'hashes': {
            'corpus': sha(CORPUS_PATH),
            'n770_controls': sha(N770_CONTROLS_PATH),
            'n771_helper': sha(N771_HELPER),
            'n777_helper': sha(N777_HELPER),
            'n779_helper': sha(N779_HELPER),
            'plan': sha(HERE / 'PLAN.md'),
            'run': sha(Path(__file__)),
        },
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'calibration': cal,
        'high_ic': {
            k: {f: v[f] for f in ('actual_d83', 'ctrl_d83_max', 'actual_max_61_105', 'ctrl_global_max_61_105', 'd_exceeding_all_32_controls')}
            for k, v in high_scans.items()
        },
        'models': {
            k: {f: v2 for f, v2 in v.items() if f != 'samples'}
            for k, v in models.items()
        },
        'seconds': result['seconds'],
    }, indent=2))


if __name__ == '__main__':
    main()
