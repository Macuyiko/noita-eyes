"""N1060: Arbitrary-P0 (S_83) local-basin & blind R2_uniq recovery capability gate
for homophonic R1 and cap-free R3. Zero actual-corpus fitting.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
TRAIN_PANELS = NAMES[:7]   # E1..E4
HELDOUT_PANELS = NAMES[7:] # W4, E5
LENGTHS = {'E1': 99, 'W1': 103, 'E2': 118, 'W2': 102, 'E3': 137, 'W3': 124, 'E4': 119, 'W4': 120, 'E5': 114}
HEADERS = {'E1': 50, 'W1': 80, 'E2': 36, 'W2': 76, 'E3': 63, 'W3': 34, 'E4': 27, 'W4': 77, 'E5': 33}
UNIQ_START = {'E1': 0, 'W1': 23, 'E2': 23, 'W2': 1, 'E3': 4, 'W3': 4, 'E4': 8, 'W4': 19, 'E5': 19}

ALPHA_37 = ' abcdefghijklmnopqrstuvwxyz0123456789'
WPOS_37_SIZES = {c: 2 for c in ALPHA_37}
WPOS_37_SIZES[' '] = 4
for _c in 'etaoins':
    WPOS_37_SIZES[_c] = 3

ALPHA_83 = " abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?;:'\"-()[]{}/äöÄÖ"
A83_MAP = {c: i for i, c in enumerate(ALPHA_83)}

WORDS_37 = [
    'the', 'and', 'of', 'to', 'in', 'is', 'it', 'that', 'was', 'for', 'on', 'with',
    'as', 'at', 'by', 'this', 'from', 'or', 'are', 'not', 'be', 'have', 'one', 'all',
    'they', 'were', 'we', 'there', 'can', 'an', 'each', 'which', 'their', 'if', 'will',
    'more', 'when', 'time', 'only', 'into', 'over', 'such', 'after', 'first', 'would',
    'about', 'other', 'these', 'could', 'state', 'light', 'stone', 'water', 'north',
    'south', 'river', 'field', 'house', 'table', 'clock', 'wheel', 'glass', 'paper',
    '12', '45', '89', '03', '67',
]
EN_SENTENCES = [
    "The quick light moved over the old stone wall, and seven clocks struck 12!",
    "When water meets fire in a dark room, the glass table shines with gold.",
    "Each path leads north or south; only one key opens the iron gate (No. 3).",
    "We found 45 notes inside the small green book: 'Turn the wheel twice.'",
    "After the rain stopped, three white birds sat quietly by the river field.",
    "Is it true that the black ring hides a secret mark? Ask the old keeper!",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inv_perm(p: list[int]) -> list[int]:
    r = [0] * 83
    for i, v in enumerate(p):
        r[v] = i
    return r


def comp_perm(a: list[int], b: list[int]) -> list[int]:
    return [a[b[i]] for i in range(83)]


def random_perm(rng: random.Random) -> list[int]:
    p = list(range(83))
    rng.shuffle(p)
    return p


def perturb_swaps(p: list[int], d: int, rng: random.Random) -> list[int]:
    q = p[:]
    for _ in range(d):
        i, j = rng.sample(range(83), 2)
        q[i], q[j] = q[j], q[i]
    return q


def gen_r1_plant(seed: int) -> dict:
    rng = random.Random(seed)
    # Fixed deterministic pools with SPACE occupying exact indices {0, 1, 2, 3}
    pools: dict[str, list[int]] = {}
    pools[' '] = [0, 1, 2, 3]
    rest = list(range(4, 83))
    rng.shuffle(rest)
    idx = 0
    for ch in ALPHA_37[1:]:
        sz = WPOS_37_SIZES[ch]
        pools[ch] = rest[idx:idx + sz]
        idx += sz

    def prose(n: int) -> list[str]:
        parts = []
        cur = 0
        while cur < n:
            w = rng.choice(WORDS_37)
            if parts:
                parts.append(' ')
                cur += 1
            parts.append(w)
            cur += len(w)
        return list(''.join(parts)[:n])

    texts = {nm: prose(LENGTHS[nm] - 1) for nm in NAMES}
    c02 = prose(2)
    ga = c02 + prose(22)
    for nm in ('E1', 'W1', 'E2'):
        texts[nm][:24] = ga[:]
    gb = c02 + prose(3)
    for nm in ('W2', 'E3', 'W3', 'E4', 'W4', 'E5'):
        texts[nm][:5] = gb[:]
    gb2 = gb + prose(4)
    for nm in ('E3', 'E4', 'W4', 'E5'):
        texts[nm][:9] = gb2[:]
    gb3 = gb2 + prose(11)
    for nm in ('E4', 'W4', 'E5'):
        texts[nm][:20] = gb3[:]

    u_true = {}
    for nm in NAMES:
        w_pos = 0
        prev_u = -1
        arr = []
        for ch in texts[nm]:
            pl = pools[ch]
            sel = w_pos % len(pl)
            u = pl[sel]
            if u == prev_u:
                u = pl[(sel + 1) % len(pl)]
            arr.append(u)
            prev_u = u
            w_pos = 0 if ch == ' ' else (w_pos + 1)
        u_true[nm] = arr

    p0 = random_perm(rng)
    g0 = random_perm(rng)
    g1 = random_perm(rng)
    while comp_perm(g0, g1) == comp_perm(g1, g0):
        g1 = random_perm(rng)

    ct = {}
    for nm in NAMES:
        P = p0[:]
        w = 0
        arr = [HEADERS[nm]]
        for u in u_true[nm]:
            arr.append(P[u])
            if u < 4:
                P = comp_perm(P, g0 if (w % 2 == 0) else g1)
                w = 0
            else:
                w += 1
        ct[nm] = arr

    return {
        'family': 'R1_HOMO83',
        'seed': seed,
        'P0_true': p0,
        'G0': g0, 'G1': g1,
        'u_true': u_true,
        'ct': ct,
    }


def gen_r3_plant(seed: int) -> dict:
    rng = random.Random(seed)

    def prose83(n: int) -> list[int]:
        buf = []
        while len(buf) < n:
            s = rng.choice(EN_SENTENCES)
            if buf:
                buf.append(' ')
            buf.extend(s)
        return [A83_MAP[c] for c in buf[:n]]

    u_true = {nm: prose83(LENGTHS[nm] - 1) for nm in NAMES}
    c02 = prose83(2)
    ga = c02 + prose83(22)
    for nm in ('E1', 'W1', 'E2'):
        u_true[nm][:24] = ga[:]
    gb = c02 + prose83(3)
    for nm in ('W2', 'E3', 'W3', 'E4', 'W4', 'E5'):
        u_true[nm][:5] = gb[:]
    gb2 = gb + prose83(4)
    for nm in ('E3', 'E4', 'W4', 'E5'):
        u_true[nm][:9] = gb2[:]
    gb3 = gb2 + prose83(11)
    for nm in ('E4', 'W4', 'E5'):
        u_true[nm][:20] = gb3[:]

    p0 = random_perm(rng)
    s = 37
    rs = [(x + s) % 83 for x in range(83)]
    rv = list(range(41)) + list(range(82, 40, -1))
    g = comp_perm(rv, rs)

    ct = {}
    for nm in NAMES:
        P = p0[:]
        arr = [HEADERS[nm]]
        for u in u_true[nm]:
            arr.append(P[u])
            P = comp_perm(P, g if u == 0 else rs)
        ct[nm] = arr

    return {
        'family': 'R3_CAPFREE',
        'seed': seed,
        'P0_true': p0,
        'stride': s,
        'G': g,
        'u_true': u_true,
        'ct': ct,
    }


def dec_and_r2_r1(ct: dict[str, list[int]], p0_inv: list[int], g0_inv: list[int], g1_inv: list[int], panels: tuple[str, ...]) -> tuple[int, dict[str, list[int]]]:
    """Decode panels under R1 given p0_inv; return (R2_uniq on panels, decoded dict)."""
    seen_bg = set()
    nb = 0
    dec = {}
    for nm in panels:
        body = ct[nm][1:]
        st = UNIQ_START[nm]
        invP = p0_inv[:]
        w = 0
        arr = []
        prev_u = -1
        for idx, c in enumerate(body):
            u = invP[c]
            arr.append(u)
            if idx > st:
                seen_bg.add(prev_u * 83 + u)
                nb += 1
            prev_u = u
            if u < 4:
                gi = g0_inv if (w % 2 == 0) else g1_inv
                invP = [gi[x] for x in invP]
                w = 0
            else:
                w += 1
        dec[nm] = arr
    return nb - len(seen_bg), dec


def score_r2_r1_fast(bods: list[list[int]], starts: list[int], p0_inv: list[int], g0_inv: list[int], g1_inv: list[int]) -> int:
    seen_bg = set()
    nb = 0
    for pi in range(len(bods)):
        body = bods[pi]
        st = starts[pi]
        invP = p0_inv[:]
        w = 0
        prev_u = -1
        for idx, c in enumerate(body):
            u = invP[c]
            if idx > st:
                seen_bg.add(prev_u * 83 + u)
                nb += 1
            prev_u = u
            if u < 4:
                gi = g0_inv if (w % 2 == 0) else g1_inv
                invP = [gi[x] for x in invP]
                w = 0
            else:
                w += 1
    return nb - len(seen_bg)


def dec_and_r2_r3(ct: dict[str, list[int]], p0_inv: list[int], s: int, g_inv: list[int], panels: tuple[str, ...]) -> tuple[int, dict[str, list[int]]]:
    sn = (83 - s) % 83
    seen_bg = set()
    nb = 0
    dec = {}
    for nm in panels:
        body = ct[nm][1:]
        st = UNIQ_START[nm]
        invP = p0_inv[:]
        rot_acc = 0
        arr = []
        prev_u = -1
        for idx, c in enumerate(body):
            u = (invP[c] + rot_acc) % 83
            arr.append(u)
            if idx > st:
                seen_bg.add(prev_u * 83 + u)
                nb += 1
            prev_u = u
            if u == 0:
                # Fold rot_acc into invP then apply g_inv
                invP = [g_inv[(x + rot_acc) % 83] for x in invP]
                rot_acc = 0
            else:
                rot_acc = (rot_acc + sn) % 83
        dec[nm] = arr
    return nb - len(seen_bg), dec


def score_r2_r3_fast(bods: list[list[int]], starts: list[int], p0_inv: list[int], sn: int, g_inv: list[int]) -> int:
    seen_bg = set()
    nb = 0
    for pi in range(len(bods)):
        body = bods[pi]
        st = starts[pi]
        invP = p0_inv[:]
        rot_acc = 0
        prev_u = -1
        for idx, c in enumerate(body):
            u = (invP[c] + rot_acc) % 83
            if idx > st:
                seen_bg.add(prev_u * 83 + u)
                nb += 1
            prev_u = u
            if u == 0:
                invP = [g_inv[(x + rot_acc) % 83] for x in invP]
                rot_acc = 0
            else:
                rot_acc = (rot_acc + sn) % 83
    return nb - len(seen_bg)


def run_plant_gate(plant: dict) -> dict:
    fam = plant['family']
    ct = plant['ct']
    p0_true = plant['P0_true']
    p0_inv_true = inv_perm(p0_true)
    bods_tr = [ct[nm][1:] for nm in TRAIN_PANELS]
    starts_tr = [UNIQ_START[nm] for nm in TRAIN_PANELS]

    if fam == 'R1_HOMO83':
        g0_inv = inv_perm(plant['G0'])
        g1_inv = inv_perm(plant['G1'])
        scorer = lambda pinv: score_r2_r1_fast(bods_tr, starts_tr, pinv, g0_inv, g1_inv)
        eval_full = lambda pinv, pnl: dec_and_r2_r1(ct, pinv, g0_inv, g1_inv, pnl)
    else:
        s = plant['stride']
        sn = (83 - s) % 83
        g_inv = inv_perm(plant['G'])
        scorer = lambda pinv: score_r2_r3_fast(bods_tr, starts_tr, pinv, sn, g_inv)
        eval_full = lambda pinv, pnl: dec_and_r2_r3(ct, pinv, s, g_inv, pnl)

    # Verify exact roundtrip on true key!
    true_tr_r2, dec_tr = eval_full(p0_inv_true, TRAIN_PANELS)
    true_ho_r2, dec_ho = eval_full(p0_inv_true, HELDOUT_PANELS)
    for nm in TRAIN_PANELS:
        assert dec_tr[nm] == plant['u_true'][nm]
    for nm in HELDOUT_PANELS:
        assert dec_ho[nm] == plant['u_true'][nm]

    # Part A: Exact local basin profile at d = 1, 2, 4, 8, 16, 32, random
    lrng = random.Random(plant['seed'] * 10 + 5)
    basin = {'d0_true': true_tr_r2}

    def summarize(vals: list[int]) -> dict:
        sv = sorted(vals)
        return {'min': sv[0], 'median': sv[len(sv) // 2], 'mean': sum(sv) / len(sv), 'max': sv[-1]}

    d1_vals = [scorer(perturb_swaps(p0_inv_true, 1, lrng)) for _ in range(200)]
    basin['d1_200'] = summarize(d1_vals)
    basin['d1_gt_true'] = sum(1 for v in d1_vals if v > true_tr_r2)
    for d in (2, 4, 8, 16, 32):
        vals = [scorer(perturb_swaps(p0_inv_true, d, lrng)) for _ in range(32)]
        basin[f'd{d}_32'] = summarize(vals)
    rand_vals = [scorer(random_perm(lrng)) for _ in range(64)]
    basin['random_64'] = summarize(rand_vals)

    # Part B: Blind multi-restart simulated annealing (4 restarts x 5,000 proposals = 20,000 evals)
    n_restarts = 4
    steps_per_restart = 5000
    t_start, t_end = 8.0, 0.25
    best_overall_score = -1
    best_overall_pinv = None
    restart_bests = []

    for r_idx in range(n_restarts):
        srng = random.Random(plant['seed'] * 100 + r_idx + 1)
        cur = random_perm(srng)
        cur_s = scorer(cur)
        best_r = cur_s
        best_r_pinv = cur[:]
        acc = 0
        for step in range(steps_per_restart):
            temp = t_start * ((t_end / t_start) ** (step / max(1, steps_per_restart - 1)))
            i = srng.randrange(83)
            j = srng.randrange(82)
            if j >= i:
                j += 1
            cur[i], cur[j] = cur[j], cur[i]
            ns = scorer(cur)
            delta = ns - cur_s
            if delta >= 0 or srng.random() < math.exp(delta / temp):
                cur_s = ns
                acc += 1
                if cur_s > best_r:
                    best_r = cur_s
                    best_r_pinv = cur[:]
            else:
                cur[i], cur[j] = cur[j], cur[i]
        restart_bests.append({'restart': r_idx, 'best_train_R2': best_r, 'accepted': acc})
        if best_r > best_overall_score:
            best_overall_score = best_r
            best_overall_pinv = best_r_pinv[:]

    # Evaluate frozen best training key on held-out W4, E5
    sel_ho_r2, sel_ho_dec = eval_full(best_overall_pinv, HELDOUT_PANELS)
    ho_exact = sum(
        1 for nm in HELDOUT_PANELS for a, b in zip(sel_ho_dec[nm], plant['u_true'][nm]) if a == b
    )
    ho_total = sum(len(plant['u_true'][nm]) for nm in HELDOUT_PANELS)
    ho_acc = ho_exact / ho_total
    p0_sel = inv_perm(best_overall_pinv)
    p0_matches = sum(1 for a, b in zip(p0_sel, p0_true) if a == b)
    gate_pass = (ho_acc >= 0.80) or (sel_ho_r2 >= 0.90 * true_ho_r2)

    return {
        'family': fam,
        'seed': plant['seed'],
        'true_train_R2': true_tr_r2,
        'true_heldout_R2': true_ho_r2,
        'basin_profile': basin,
        'sa_restarts': restart_bests,
        'selected_train_R2': best_overall_score,
        'selected_heldout_R2': sel_ho_r2,
        'heldout_exact_symbols': ho_exact,
        'heldout_total_symbols': ho_total,
        'heldout_symbol_accuracy': ho_acc,
        'p0_exact_slot_matches': p0_matches,
        'selected_P0': p0_sel,
        'gate_pass': gate_pass,
    }


def main() -> None:
    t0 = time.perf_counter()
    plants = [
        gen_r1_plant(106000),
        gen_r1_plant(106001),
        gen_r3_plant(106002),
        gen_r3_plant(106003),
    ]
    reports = [run_plant_gate(pl) for pl in plants]

    r1_pass = all(r['gate_pass'] for r in reports if r['family'] == 'R1_HOMO83')
    r3_pass = all(r['gate_pass'] for r in reports if r['family'] == 'R3_CAPFREE')

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1060',
        'schema': 'r1-r3-arbitrary-p0-gate-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'actual_corpus_fits': 0,
        'family_gate_passed': {'R1_HOMO83': r1_pass, 'R3_CAPFREE': r3_pass},
        'plants': reports,
    }
    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    # Save plant keys & ciphertexts for independent audit
    (EXP_DIR / 'plants_archive.json').write_text(json.dumps(plants, indent=2), encoding='utf-8')
    print(f'N1060 DONE in {elapsed:.2f}s | R1_pass={r1_pass} R3_pass={r3_pass}')


if __name__ == '__main__':
    main()
