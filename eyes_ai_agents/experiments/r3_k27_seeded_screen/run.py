"""N1050: Exact K=27 all-universal-stride (s=27..56) affine-P0 (1,225,080 keys) and
16-bit Park-Miller Fisher-Yates P0 (23,592,600 keys) screen for compact R3 ciphers.
"""
from __future__ import annotations

import hashlib
import json
import random
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = {'E1': 99, 'W1': 103, 'E2': 118, 'W2': 102, 'E3': 137, 'W3': 124, 'E4': 119, 'W4': 120, 'E5': 114}
HEADERS = {'E1': 50, 'W1': 80, 'E2': 36, 'W2': 76, 'E3': 63, 'W3': 34, 'E4': 27, 'W4': 77, 'E5': 33}

K = 27
ALPHABET = ' abcdefghijklmnopqrstuvwxyz'
CHAR_TO_ID = {c: i for i, c in enumerate(ALPHABET)}
SPACE_ID = 0
STRIDES = list(range(27, 57))  # all 30 universal-no-double strides for K=27
G_NAMES = ('G_SWAP01', 'G_REV27', 'G_REV_TAIL', 'G_FARO82', 'G_MONGEAN', 'G_INV83')

WORDS_27 = [
    'the', 'and', 'of', 'to', 'in', 'is', 'it', 'that', 'was', 'for', 'on', 'with',
    'as', 'at', 'by', 'this', 'from', 'or', 'are', 'not', 'be', 'have', 'one', 'all',
    'they', 'were', 'we', 'there', 'can', 'an', 'each', 'which', 'their', 'if', 'will',
    'more', 'when', 'time', 'only', 'into', 'over', 'such', 'after', 'first', 'would',
    'about', 'other', 'these', 'could', 'state', 'light', 'stone', 'water', 'north',
    'south', 'river', 'field', 'house', 'table', 'clock', 'wheel', 'glass', 'paper',
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def invert_perm(p: list[int]) -> list[int]:
    inv = [0] * 83
    for i, v in enumerate(p):
        inv[v] = i
    return inv


def compose_perm(p: list[int], q: list[int]) -> list[int]:
    return [p[q[x]] for x in range(83)]


def rot_perm(s: int) -> list[int]:
    return [(x + s) % 83 for x in range(83)]


def build_G(gname: str, s: int) -> list[int]:
    rs = rot_perm(s)
    if gname == 'G_SWAP01':
        sw = list(range(83))
        sw[0], sw[1] = 1, 0
        g = compose_perm(rs, sw)
    elif gname == 'G_REV27':
        rv = list(range(26, -1, -1)) + list(range(27, 83))
        g = compose_perm(rs, rv)
    elif gname == 'G_REV_TAIL':
        rv = list(range(27)) + list(range(82, 26, -1))
        g = compose_perm(rv, rs)
    elif gname == 'G_FARO82':
        faro = [0] + [v for k in range(41) for v in (1 + k, 42 + k)]
        g = compose_perm(faro, rs)
    elif gname == 'G_MONGEAN':
        g = list(range(82, -1, -2)) + list(range(1, 82, 2))
    elif gname == 'G_INV83':
        inv_tbl = [0] + [pow(x, 81, 83) for x in range(1, 83)]
        g = [inv_tbl[rs[x]] for x in range(83)]
    else:
        raise ValueError(gname)
    assert len(set(g)) == 83 and 0 not in g[:K] and compose_perm(g, rs) != compose_perm(rs, g)
    return g


def pm_fy_deck(seed: int) -> list[int]:
    """Durstenfeld/swap-last Fisher-Yates 83-deck using Park-Miller LCG (16807 mod 2147483647)."""
    a = list(range(83))
    st = seed
    for i in range(82, 0, -1):
        st = (16807 * st) % 2147483647
        j = st % (i + 1)
        a[i], a[j] = a[j], a[i]
    return a


def r3_encrypt_panel(pt: list[int], p0: list[int], s: int, g: list[int]) -> list[int]:
    rs = rot_perm(s)
    P = p0[:]
    ct = []
    for p in pt:
        ct.append(P[p])
        P = compose_perm(P, g if p == 0 else rs)
    return ct


def check_general_p0_inv(
    bodies_ct: dict[str, list[int]],
    p0_inv: list[int],
    s: int,
    g_inv: list[int],
    panel_order: tuple[str, ...] = NAMES,
) -> tuple[bool, dict]:
    """Exact R3 check for ANY P0 (given p0_inv) via op-history folding (lossless)."""
    s_neg = (83 - s) % 83
    for nm in panel_order:
        ct = bodies_ct[nm]
        ops: list[int] = []  # 1 = apply g_inv; <= 0 = add (-op) mod 83
        rot_acc = 0
        for t, c in enumerate(ct):
            x = p0_inv[c]
            for op in ops:
                x = g_inv[x] if op == 1 else (x - op) % 83
            pt_val = (x + rot_acc) % 83
            if pt_val >= K:
                return False, {'panel': nm, 'pos': t + 1, 'bad_p': pt_val}
            if pt_val == 0:
                if rot_acc:
                    ops.append(-rot_acc)
                    rot_acc = 0
                ops.append(1)
            else:
                rot_acc = (rot_acc + s_neg) % 83
    return True, {}


def screen_affine(corpus: dict[str, list[int]], g_invs: dict[tuple[str, int], list[int]], panel_order: tuple[str, ...] = NAMES) -> dict:
    bodies = {nm: corpus[nm][1:] for nm in NAMES}
    a_invs = [0] + [pow(a, 81, 83) for a in range(1, 83)]
    c0, c1, c2 = bodies[panel_order[0]][0], bodies[panel_order[0]][1], bodies[panel_order[0]][2]

    # Precompute valid (a, b) surviving t=0 (independent of s and G!)
    valid_ab = []
    for a in range(1, 83):
        ai = a_invs[a]
        for b in range(83):
            p0 = (ai * (c0 - b)) % 83
            if p0 < K:
                valid_ab.append((a, b, ai, p0, (ai * (c1 - b)) % 83, (ai * (c2 - b)) % 83))

    survivors = []
    max_depth = -1
    best_fail = None
    total_tested = len(G_NAMES) * len(STRIDES) * 82 * 83

    for s in STRIDES:
        s_neg = (83 - s) % 83
        # Filter non-space p0 at t=1 once per s (independent of G!)
        for a, b, ai, p0, x1, x2 in valid_ab:
            if p0 != 0:
                p1 = (x1 + s_neg) % 83
                if p1 >= K:
                    continue
                if p1 != 0:
                    p2 = (x2 + 2 * s_neg) % 83
                    if p2 >= K:
                        continue
            # Build p0_inv only if needed, or check per G
            p0_inv = None
            for gname in G_NAMES:
                gi = g_invs[(gname, s)]
                if p0 == 0:
                    p1 = gi[x1]
                    if p1 >= K:
                        continue
                if p0_inv is None:
                    p0_inv = [(ai * (c - b)) % 83 for c in range(83)]
                ok, info = check_general_p0_inv(bodies, p0_inv, s, gi, panel_order=panel_order)
                if ok:
                    survivors.append({'G': gname, 's': s, 'a': a, 'b': b})
                else:
                    score = panel_order.index(info['panel']) * 200 + info['pos']
                    if score > max_depth:
                        max_depth = score
                        best_fail = {'G': gname, 's': s, 'a': a, 'b': b, **info}

    return {
        'total_tested': total_tested,
        't0_deck_survivors': len(valid_ab),
        'survivors_count': len(survivors),
        'survivors': survivors,
        'deepest_failure': best_fail,
    }


def precompute_pm_decks_passing_c0(c0: int, c1: int, c2: int) -> list[tuple[int, int, int, int, int, list[int]]]:
    """Generate all 65,535 * 2 Park-Miller FY decks and keep exact subset with p0_inv[c0] < 27."""
    kept = []
    for seed in range(1, 65536):
        deck = pm_fy_deck(seed)
        # orient 0: pos of c0 in deck
        idx0 = deck.index(c0)
        if idx0 < K:
            inv0 = invert_perm(deck)
            kept.append((seed, 0, idx0, inv0[c1], inv0[c2], inv0))
        # orient 1: reversed deck -> index of c0 is 82 - idx0
        idx1 = 82 - idx0
        if idx1 < K:
            inv1 = [82 - v for v in invert_perm(deck)]
            kept.append((seed, 1, idx1, inv1[c1], inv1[c2], inv1))
    return kept


def screen_pm_decks(
    corpus: dict[str, list[int]],
    g_invs: dict[tuple[str, int], list[int]],
    precomputed_decks: list[tuple[int, int, int, int, int, list[int]]] | None = None,
    panel_order: tuple[str, ...] = NAMES,
) -> dict:
    bodies = {nm: corpus[nm][1:] for nm in NAMES}
    c0, c1, c2 = bodies[panel_order[0]][0], bodies[panel_order[0]][1], bodies[panel_order[0]][2]
    kept = precomputed_decks if precomputed_decks is not None else precompute_pm_decks_passing_c0(c0, c1, c2)

    survivors = []
    max_depth = -1
    best_fail = None
    total_tested = 65535 * 2 * len(STRIDES) * len(G_NAMES)

    for s in STRIDES:
        s_neg = (83 - s) % 83
        s2_neg = (2 * s_neg) % 83
        for seed, orient, p0, x1, x2, p0_inv in kept:
            if p0 != 0:
                p1 = (x1 + s_neg) % 83
                if p1 >= K:
                    continue
                if p1 != 0:
                    p2 = (x2 + s2_neg) % 83
                    if p2 >= K:
                        continue
            for gname in G_NAMES:
                gi = g_invs[(gname, s)]
                if p0 == 0:
                    if gi[x1] >= K:
                        continue
                ok, info = check_general_p0_inv(bodies, p0_inv, s, gi, panel_order=panel_order)
                if ok:
                    survivors.append({'G': gname, 's': s, 'seed': seed, 'orient': orient})
                else:
                    score = panel_order.index(info['panel']) * 200 + info['pos']
                    if score > max_depth:
                        max_depth = score
                        best_fail = {'G': gname, 's': s, 'seed': seed, 'orient': orient, **info}

    return {
        'total_tested': total_tested,
        't0_deck_survivors': len(kept),
        'survivors_count': len(survivors),
        'survivors': survivors,
        'deepest_failure': best_fail,
    }


def gen_prose(rng: random.Random, length: int) -> list[int]:
    parts = []
    cur = 0
    while cur < length:
        w = rng.choice(WORDS_27)
        if parts:
            parts.append(' ')
            cur += 1
        parts.append(w)
        cur += len(w)
    return [CHAR_TO_ID[c] for c in ''.join(parts)[:length]]


def run_calibrations(g_invs: dict[tuple[str, int], list[int]]) -> dict:
    # Part A: 12 fresh affine positives (2 per G)
    cal_a = []
    for idx, gname in enumerate(G_NAMES):
        for rep in range(2):
            seed = 105000 + idx * 10 + rep
            rng = random.Random(seed)
            s = STRIDES[rng.randrange(len(STRIDES))]
            a = rng.randrange(1, 83)
            b = rng.randrange(83)
            p0 = [(a * x + b) % 83 for x in range(83)]
            g = build_G(gname, s)
            pts = {nm: gen_prose(rng, LENGTHS[nm] - 1) for nm in NAMES}
            ct_full = {nm: [HEADERS[nm]] + r3_encrypt_panel(pts[nm], p0, s, g) for nm in NAMES}
            res = screen_affine(ct_full, g_invs, panel_order=NAMES[:7])
            exp = {'G': gname, 's': s, 'a': a, 'b': b}
            assert exp in res['survivors'] and len(res['survivors']) <= 4, f'Cal A {seed} mismatch: {res["survivors"]}'
            ok_ho, _ = check_general_p0_inv({nm: ct_full[nm][1:] for nm in NAMES}, invert_perm(p0), s, g_invs[(gname, s)], panel_order=NAMES[7:])
            assert ok_ho
            cal_a.append({'seed': seed, 'true_key': exp, 'true_key_recovered': True, 'total_survivors': len(res['survivors']), 'heldout_exact': True})

    # Part B: 6 fresh PM Fisher-Yates positives (1 per G)
    cal_b = []
    for idx, gname in enumerate(G_NAMES):
        seed_gen = 105060 + idx
        rng = random.Random(seed_gen)
        s = STRIDES[rng.randrange(len(STRIDES))]
        pm_seed = rng.randrange(1, 65536)
        orient = rng.randrange(2)
        deck = pm_fy_deck(pm_seed)
        p0 = deck if orient == 0 else deck[::-1]
        g = build_G(gname, s)
        pts = {nm: gen_prose(rng, LENGTHS[nm] - 1) for nm in NAMES}
        ct_full = {nm: [HEADERS[nm]] + r3_encrypt_panel(pts[nm], p0, s, g) for nm in NAMES}
        res = screen_pm_decks(ct_full, g_invs, panel_order=NAMES[:7])
        exp = {'G': gname, 's': s, 'seed': pm_seed, 'orient': orient}
        assert exp in res['survivors'] and len(res['survivors']) <= 4, f'Cal B {seed_gen} mismatch: {res["survivors"]}'
        ok_ho, _ = check_general_p0_inv({nm: ct_full[nm][1:] for nm in NAMES}, invert_perm(p0), s, g_invs[(gname, s)], panel_order=NAMES[7:])
        assert ok_ho
        cal_b.append({'seed': seed_gen, 'true_key': exp, 'true_key_recovered': True, 'total_survivors': len(res['survivors']), 'heldout_exact': True})

    return {'part_a_12_plants': cal_a, 'part_b_6_plants': cal_b, 'all_pass': True}


def main() -> None:
    t0 = time.perf_counter()
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    g_invs = {(gn, s): invert_perm(build_G(gn, s)) for gn in G_NAMES for s in STRIDES}

    # 1. Calibrations (12 Part A + 6 Part B)
    cal = run_calibrations(g_invs)

    # 2. Part A on actual data/corpus.json + 8 global relabeling controls
    part_a_actual = screen_affine(corpus, g_invs)
    rng_ca = random.Random(105080)
    ctrl_a = []
    for _ in range(8):
        perm = list(range(83))
        rng_ca.shuffle(perm)
        cc = {nm: [perm[v] for v in corpus[nm]] for nm in NAMES}
        ctrl_a.append(screen_affine(cc, g_invs)['survivors_count'])

    # 3. Part B on actual data/corpus.json + 4 global relabeling controls
    part_b_actual = screen_pm_decks(corpus, g_invs)
    rng_cb = random.Random(105090)
    ctrl_b = []
    for _ in range(4):
        perm = list(range(83))
        rng_cb.shuffle(perm)
        cc = {nm: [perm[v] for v in corpus[nm]] for nm in NAMES}
        ctrl_b.append(screen_pm_decks(cc, g_invs)['survivors_count'])

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1050',
        'schema': 'r3-k27-seeded-screen-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'calibrations': cal,
        'part_a_affine_k27': {
            'actual': part_a_actual,
            'controls_8_survivor_counts': ctrl_a,
        },
        'part_b_pm_fy_k27': {
            'actual': part_b_actual,
            'controls_4_survivor_counts': ctrl_b,
        },
    }
    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'N1050 DONE in {elapsed:.2f}s')
    print('Part A actual:', part_a_actual['survivors_count'], '/', part_a_actual['total_tested'], 'deepest:', part_a_actual['deepest_failure'])
    print('Part B actual:', part_b_actual['survivors_count'], '/', part_b_actual['total_tested'], 'deepest:', part_b_actual['deepest_failure'])


if __name__ == '__main__':
    main()
