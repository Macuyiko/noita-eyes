"""N1047: Compact right-update trigger generative screen (word-length & zero-homophony variants).

Tests 5 compact, 100%-reversible right-update trigger ciphers on 16 fresh 37-char English
planted corpora (seeds 104700..104715). No target key fitting or plaintext claims.
"""
from __future__ import annotations

import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
CORPUS_PATH = ROOT / 'data/corpus.json'
PLAN_PATH = EXP_DIR / 'PLAN.md'

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = {'E1': 99, 'W1': 103, 'E2': 118, 'W2': 102, 'E3': 137, 'W3': 124, 'E4': 119, 'W4': 120, 'E5': 114}
HEADERS = {'E1': 50, 'W1': 80, 'E2': 36, 'W2': 76, 'E3': 63, 'W3': 34, 'E4': 27, 'W4': 77, 'E5': 33}

ALPHABET = ' abcdefghijklmnopqrstuvwxyz0123456789'
assert len(ALPHABET) == 37
CHAR_TO_ID = {c: i for i, c in enumerate(ALPHABET)}
SPACE_ID = CHAR_TO_ID[' ']
VOWEL_OR_SPACE_IDS = {CHAR_TO_ID[c] for c in ' aeiou'}

POOL_SIZES = {c: 2 for c in ALPHABET}
POOL_SIZES[' '] = 4
for _c in 'etaoins':
    POOL_SIZES[_c] = 3
assert sum(POOL_SIZES.values()) == 83

WORDS_GEN = [
    'the', 'and', 'of', 'to', 'in', 'is', 'it', 'that', 'was', 'for', 'on', 'with',
    'as', 'at', 'by', 'this', 'from', 'or', 'are', 'not', 'be', 'have', 'one', 'all',
    'they', 'were', 'we', 'there', 'can', 'an', 'each', 'which', 'their', 'if', 'will',
    'more', 'when', 'time', 'only', 'into', 'over', 'such', 'after', 'first', 'would',
    'about', 'other', 'these', 'could', 'state', 'light', 'stone', 'water', 'north',
    'south', 'river', 'field', 'house', 'table', 'clock', 'wheel', 'glass', 'paper',
    'music', 'green', 'white', 'black', 'seven', 'three', 'eight', '12', '45', '89', '03', '67',
]
WORDS_4_A = ['west', 'gold', 'dark', 'salt', 'wind', 'iron', 'cold', 'path', 'tree', 'ring']
WORDS_4_B = ['east', 'blue', 'warm', 'sand', 'rain', 'wood', 'soft', 'road', 'leaf', 'bell']
WORDS_3_A = ['sun', 'red', 'old', 'low', 'dry', 'big']
WORDS_3_B = ['fog', 'ink', 'new', 'far', 'wet', 'dim']
WORDS_2_A = ['up', 'by', 'no', 'at']
WORDS_2_B = ['on', 'to', 'so', 'in']

SEEDS = list(range(104700, 104716))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def random_perm(rng: random.Random, n: int = 83) -> list[int]:
    p = list(range(n))
    rng.shuffle(p)
    return p


def invert_perm(p: list[int]) -> list[int]:
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return inv


def compose_perm(p: list[int], q: list[int]) -> list[int]:
    return [p[q[x]] for x in range(len(p))]


def rot_perm(stride: int, n: int = 83) -> list[int]:
    return [(x + stride) % n for x in range(n)]


def random_disjoint_trigger_perm(rng: random.Random, forbidden_targets: set[int], domain_size: int = 37) -> list[int]:
    """Return a random 83-permutation G such that G[0..domain_size-1] avoids forbidden_targets."""
    allowed = [v for v in range(83) if v not in forbidden_targets]
    assert len(allowed) >= domain_size
    rng.shuffle(allowed)
    front = allowed[:domain_size]
    rest = [v for v in range(83) if v not in set(front)]
    rng.shuffle(rest)
    g = front + rest
    assert len(set(g)) == 83 and not (set(g[:domain_size]) & forbidden_targets)
    return g


def make_homophone_tables(rng: random.Random) -> tuple[list[list[int]], list[int]]:
    syms = list(range(83))
    rng.shuffle(syms)
    pools: list[list[int]] = []
    owner = [-1] * 83
    pos = 0
    for cid, ch in enumerate(ALPHABET):
        sz = POOL_SIZES[ch]
        pl = syms[pos:pos + sz]
        pools.append(pl)
        for u in pl:
            owner[u] = cid
        pos += sz
    return pools, owner


def gen_prose(rng: random.Random, length: int) -> list[int]:
    parts = []
    cur = 0
    while cur < length:
        w = rng.choice(WORDS_GEN)
        if parts:
            parts.append(' ')
            cur += 1
        parts.append(w)
        cur += len(w)
    return [CHAR_TO_ID[c] for c in ''.join(parts)[:length]]


def generate_planted_plaintexts(seed: int) -> dict[str, list[int]]:
    rng = random.Random(seed)
    bodies = {p: gen_prose(rng, LENGTHS[p] - 1) for p in NAMES}

    common_0_2 = gen_prose(rng, 2)
    grp_a = common_0_2 + gen_prose(rng, 22)
    for p in ('E1', 'W1', 'E2'):
        bodies[p][0:24] = grp_a[:]
    w4_e1 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_A)]
    w4_w1 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    while any(a == b for a, b in zip(w4_e1, w4_w1)):
        w4_w1 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    bodies['E1'][23] = bodies['W1'][23] = bodies['E2'][23] = SPACE_ID
    bodies['E1'][24:28] = w4_e1
    bodies['W1'][24:28] = w4_w1
    shared_28_32 = [SPACE_ID] + [CHAR_TO_ID[c] for c in rng.choice(WORDS_2_A)] + [SPACE_ID]
    bodies['E1'][28:32] = bodies['W1'][28:32] = shared_28_32[:]
    w4_e1_2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_A)]
    w4_w1_2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    while any(a == b for a, b in zip(w4_e1_2, w4_w1_2)):
        w4_w1_2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    bodies['E1'][32:36] = w4_e1_2
    bodies['W1'][32:36] = w4_w1_2
    shared_36_49 = [SPACE_ID] + gen_prose(rng, 12)
    bodies['E1'][36:49] = bodies['W1'][36:49] = shared_36_49[:]
    while bodies['E2'][24] in (bodies['E1'][24], bodies['W1'][24]):
        bodies['E2'][24] = rng.randrange(1, 27)

    grp_b_0_5 = common_0_2 + gen_prose(rng, 3)
    while grp_b_0_5[2] == grp_a[2]:
        grp_b_0_5[2] = rng.randrange(1, 27)
    for p in ('W2', 'E3', 'W3', 'E4', 'W4', 'E5'):
        bodies[p][0:5] = grp_b_0_5[:]
    grp_b2 = grp_b_0_5 + gen_prose(rng, 4)
    for p in ('E3', 'E4', 'W4', 'E5'):
        bodies[p][0:9] = grp_b2[:]
    grp_b3 = grp_b2 + gen_prose(rng, 11)
    grp_b3[19] = SPACE_ID
    for p in ('E4', 'W4', 'E5'):
        bodies[p][0:20] = grp_b3[:]
    e4_w4 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_A)]
    e5_w4 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    while any(a == b for a, b in zip(e4_w4, e5_w4)):
        e5_w4 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    bodies['E4'][20:24] = e4_w4
    bodies['E5'][20:24] = e5_w4
    bodies['E4'][24:27] = bodies['E5'][24:27] = [SPACE_ID, CHAR_TO_ID['a'], CHAR_TO_ID['t']]
    bodies['E4'][27] = CHAR_TO_ID['s']
    bodies['E5'][27] = CHAR_TO_ID['m']
    bodies['E4'][28:31] = bodies['E5'][28:31] = [SPACE_ID, CHAR_TO_ID['i'], CHAR_TO_ID['n']]
    bodies['E4'][31:34] = [CHAR_TO_ID[c] for c in rng.choice(WORDS_3_A)]
    bodies['E5'][31:34] = [CHAR_TO_ID[c] for c in rng.choice(WORDS_3_B)]
    bodies['E4'][34] = bodies['E5'][34] = SPACE_ID
    bodies['E4'][35:37] = [CHAR_TO_ID[c] for c in rng.choice(WORDS_2_A)]
    bodies['E5'][35:37] = [CHAR_TO_ID[c] for c in rng.choice(WORDS_2_B)]
    bodies['E4'][37:40] = bodies['E5'][37:40] = [SPACE_ID, CHAR_TO_ID['t'], CHAR_TO_ID['o']]

    # Planted H5, H1, H3 (consistent mutual overlap)
    bodies['E2'][33:61] = bodies['W1'][28:56][:]
    bodies['E2'][73:105] = bodies['E2'][38:70][:]
    h3_phrase = [SPACE_ID] + gen_prose(rng, 33)
    bodies['E4'][67:101] = h3_phrase[:]
    bodies['W4'][70:104] = h3_phrase[:]
    return bodies


# ---------------- 5 Compact Right-Update Ciphers ----------------

def run_r1(bodies: dict[str, list[int]], rng: random.Random) -> tuple[dict, dict[str, list[int]]]:
    p0 = random_perm(rng, 83)
    g0 = random_perm(rng, 83)
    g1 = random_perm(rng, 83)
    while compose_perm(g0, g1) == compose_perm(g1, g0):
        g1 = random_perm(rng, 83)
    pools, owner = make_homophone_tables(rng)
    key = {'P0': p0, 'G0': g0, 'G1': g1, 'pools': pools, 'owner': owner}
    out = {}
    for nm in NAMES:
        pt = bodies[nm]
        P = p0[:]
        w_pos = 0
        prev_c = -1
        ct = []
        for p in pt:
            pl = pools[p]
            idx = w_pos % len(pl)
            c = P[pl[idx]]
            if c == prev_c:
                c = P[pl[(idx + 1) % len(pl)]]
            ct.append(c)
            prev_c = c
            if p == SPACE_ID:
                P = compose_perm(P, g0 if (w_pos % 2 == 0) else g1)
                w_pos = 0
            else:
                w_pos += 1
        # Exact inverse
        Pd = p0[:]
        wd = 0
        dec = []
        for c in ct:
            p = owner[invert_perm(Pd)[c]]
            dec.append(p)
            if p == SPACE_ID:
                Pd = compose_perm(Pd, g0 if (wd % 2 == 0) else g1)
                wd = 0
            else:
                wd += 1
        assert dec == pt
        out[nm] = [HEADERS[nm]] + ct
    return key, out


def run_r2(bodies: dict[str, list[int]], rng: random.Random) -> tuple[dict, dict[str, list[int]]]:
    p0 = random_perm(rng, 83)
    rot = rot_perm(37, 83)
    h0 = random_disjoint_trigger_perm(rng, {SPACE_ID}, 37)
    h1 = random_disjoint_trigger_perm(rng, {SPACE_ID}, 37)
    while compose_perm(h0, h1) == compose_perm(h1, h0) or compose_perm(h0, rot) == compose_perm(rot, h0):
        h1 = random_disjoint_trigger_perm(rng, {SPACE_ID}, 37)
    key = {'P0': p0, 'stride': 37, 'H0': h0, 'H1': h1}
    out = {}
    for nm in NAMES:
        pt = bodies[nm]
        P = p0[:]
        w_pos = 0
        ct = []
        for p in pt:
            c = P[p]
            ct.append(c)
            if p == SPACE_ID:
                P = compose_perm(P, h0 if (w_pos % 2 == 0) else h1)
                w_pos = 0
            else:
                P = compose_perm(P, rot)
                w_pos += 1
        # Verify universal body lag1 == 0 and exact inverse
        assert all(ct[i] != ct[i + 1] for i in range(len(ct) - 1))
        Pd = p0[:]
        wd = 0
        dec = []
        for c in ct:
            p = invert_perm(Pd)[c]
            assert 0 <= p < 37
            dec.append(p)
            if p == SPACE_ID:
                Pd = compose_perm(Pd, h0 if (wd % 2 == 0) else h1)
                wd = 0
            else:
                Pd = compose_perm(Pd, rot)
                wd += 1
        assert dec == pt
        out[nm] = [HEADERS[nm]] + ct
    return key, out


def run_r3(bodies: dict[str, list[int]], rng: random.Random, stride: int) -> tuple[dict, dict[str, list[int]]]:
    p0 = random_perm(rng, 83)
    rot = rot_perm(stride, 83)
    g = random_disjoint_trigger_perm(rng, {SPACE_ID}, 37)
    while compose_perm(g, rot) == compose_perm(rot, g):
        g = random_disjoint_trigger_perm(rng, {SPACE_ID}, 37)
    key = {'P0': p0, 'stride': stride, 'G': g}
    out = {}
    for nm in NAMES:
        pt = bodies[nm]
        P = p0[:]
        ct = []
        for p in pt:
            c = P[p]
            ct.append(c)
            P = compose_perm(P, g if p == SPACE_ID else rot)
        assert all(ct[i] != ct[i + 1] for i in range(len(ct) - 1))
        Pd = p0[:]
        dec = []
        for c in ct:
            p = invert_perm(Pd)[c]
            assert 0 <= p < 37
            dec.append(p)
            Pd = compose_perm(Pd, g if p == SPACE_ID else rot)
        assert dec == pt
        out[nm] = [HEADERS[nm]] + ct
    return key, out


def run_r4(bodies: dict[str, list[int]], rng: random.Random) -> tuple[dict, dict[str, list[int]]]:
    p0 = random_perm(rng, 83)
    rot = rot_perm(41, 83)
    # Trigger on vowels/space: G[0..36] must avoid VOWEL_OR_SPACE_IDS (in fact avoid all 0..36)
    g = random_disjoint_trigger_perm(rng, set(range(37)), 37)
    while compose_perm(g, rot) == compose_perm(rot, g):
        g = random_disjoint_trigger_perm(rng, set(range(37)), 37)
    key = {'P0': p0, 'stride': 41, 'G': g}
    out = {}
    for nm in NAMES:
        pt = bodies[nm]
        P = p0[:]
        ct = []
        for p in pt:
            c = P[p]
            ct.append(c)
            P = compose_perm(P, g if p in VOWEL_OR_SPACE_IDS else rot)
        assert all(ct[i] != ct[i + 1] for i in range(len(ct) - 1))
        Pd = p0[:]
        dec = []
        for c in ct:
            p = invert_perm(Pd)[c]
            assert 0 <= p < 37
            dec.append(p)
            Pd = compose_perm(Pd, g if p in VOWEL_OR_SPACE_IDS else rot)
        assert dec == pt
        out[nm] = [HEADERS[nm]] + ct
    return key, out


# ---------------- Evaluation Metrics (Body-only lags explicit) ----------------

def measure_body_lags(corpus: dict[str, list[int]]) -> list[int]:
    lags = [0, 0, 0, 0]
    for name in NAMES:
        seq = corpus[name][1:]
        n = len(seq)
        for k in range(1, 5):
            lags[k - 1] += sum(1 for i in range(n - k) if seq[i] == seq[i + k])
    return lags


def measure_ic34(corpus: dict[str, list[int]]) -> float:
    denom = 34 * 33 / 2
    vals = []
    for name in NAMES:
        seq = corpus[name][1:]
        for i in range(len(seq) - 34 + 1):
            c = Counter(seq[i:i + 34])
            vals.append(sum(v * (v - 1) // 2 for v in c.values()) / denom)
    return sum(vals) / len(vals)


def measure_max_col_ic(corpus: dict[str, list[int]], d_max: int = 60) -> float:
    best = 0.0
    for d in range(2, d_max + 1):
        matches = pairs = 0
        for name in NAMES:
            body = corpus[name][1:]
            for col in range(d):
                cnt = Counter(body[col::d])
                m = sum(cnt.values())
                if m >= 2:
                    pairs += m * (m - 1) // 2
                    matches += sum(v * (v - 1) // 2 for v in cnt.values())
        if pairs > 0:
            best = max(best, matches / pairs)
    return best


def measure_resyncs(corpus: dict[str, list[int]]) -> dict:
    e1w1_exact13 = (corpus['E1'][37:50] == corpus['W1'][37:50])
    e1w1_exact4 = (corpus['E1'][29:33] == corpus['W1'][29:33])
    e4e5_exact3_after28 = (corpus['E4'][29:32] == corpus['E5'][29:32])
    e4e5_exact3_25 = (corpus['E4'][25:28] == corpus['E5'][25:28])
    total_runs = total_cells = 0
    for i in range(len(NAMES)):
        for j in range(i + 1, len(NAMES)):
            a, b = corpus[NAMES[i]], corpus[NAMES[j]]
            m = min(len(a), len(b))
            fd = next((k for k in range(1, m) if a[k] != b[k]), None)
            if fd is None:
                continue
            cur = 0
            for k in range(fd + 1, m):
                if a[k] == b[k]:
                    cur += 1
                else:
                    if cur >= 3:
                        total_runs += 1
                        total_cells += cur
                    cur = 0
            if cur >= 3:
                total_runs += 1
                total_cells += cur
    return {
        'e1w1_37_50_exact': e1w1_exact13,
        'e1w1_29_33_exact': e1w1_exact4,
        'e4e5_29_32_exact': e4e5_exact3_after28,
        'e4e5_25_28_exact': e4e5_exact3_25,
        'total_runs': total_runs,
        'total_cells': total_cells,
    }


def best_deranged_R_in_slice(a: list[int], b: list[int]) -> tuple[bool, int, int]:
    n = len(a)
    fwd, bwd = {}, {}
    full_ok = True
    for x, y in zip(a, b):
        if x == y or (x in fwd and fwd[x] != y) or (y in bwd and bwd[y] != x):
            full_ok = False
            break
        fwd[x] = y
        bwd[y] = x
    full_r = (n - len(fwd)) if full_ok else 0

    best_r = 0
    for i in range(n):
        f2, b2 = {}, {}
        for j in range(i, n):
            x, y = a[j], b[j]
            if x == y or f2.get(x, y) != y or b2.get(y, x) != x:
                break
            f2[x] = y
            b2[y] = x
            r = (j - i + 1) - len(f2)
            if r > best_r:
                best_r = r
    return full_ok, full_r, best_r


def max_deranged_R_parity(corpus: dict[str, list[int]], exclude_e4w4: bool = True) -> dict[str, int]:
    ans = {'even': 0, 'odd': 0}
    for i in range(len(NAMES)):
        pa = NAMES[i]
        A = corpus[pa]
        la = len(A)
        for j in range(i, len(NAMES)):
            pb = NAMES[j]
            B = corpus[pb]
            lb = len(B)
            same = (i == j)
            d_lo = 1 if same else -(la - 2)
            d_hi = lb - 2
            for d in range(d_lo, d_hi + 1):
                if exclude_e4w4 and pa == 'E4' and pb == 'W4' and d == 3:
                    continue
                parity = 'odd' if (d & 1) else 'even'
                a0 = max(1, 1 - d)
                a1 = min(la, lb - d)
                if a1 - a0 < 2:
                    continue
                last_a, last_b, cnt_a = {}, {}, {}
                dist = 0
                l = a0
                for r in range(a0, a1):
                    va, vb = A[r], B[r + d]
                    if va == vb:
                        cnt_a.clear()
                        dist = 0
                        l = r + 1
                        last_a[va] = r
                        last_b[vb] = r
                        continue
                    new_l = l
                    if va in last_a and last_a[va] >= new_l and B[last_a[va] + d] != vb:
                        new_l = last_a[va] + 1
                    if vb in last_b and last_b[vb] >= new_l and A[last_b[vb]] != va:
                        new_l = last_b[vb] + 1
                    if same and r - new_l + 1 > d:
                        new_l = r - d + 1
                    while l < new_l:
                        ov = A[l]
                        cnt_a[ov] -= 1
                        if cnt_a[ov] == 0:
                            del cnt_a[ov]
                            dist -= 1
                        l += 1
                    if va not in cnt_a:
                        cnt_a[va] = 1
                        dist += 1
                    else:
                        cnt_a[va] += 1
                    last_a[va] = r
                    last_b[vb] = r
                    cr = (r - l + 1) - dist
                    if cr > ans[parity]:
                        ans[parity] = cr
    return ans


def evaluate_corpus(corpus: dict[str, list[int]]) -> dict:
    distinct_body = len({v for seq in corpus.values() for v in seq[1:]})
    lags = measure_body_lags(corpus)
    ic34 = measure_ic34(corpus)
    col_ic = measure_max_col_ic(corpus)
    resync = measure_resyncs(corpus)
    h3_ok, h3_fr, h3_br = best_deranged_R_in_slice(corpus['E4'][68:102], corpus['W4'][71:105])
    h5_ok, h5_fr, h5_br = best_deranged_R_in_slice(corpus['W1'][29:57], corpus['E2'][34:62])
    h1_ok, h1_fr, h1_br = best_deranged_R_in_slice(corpus['E2'][39:71], corpus['E2'][74:106])
    par_max = max_deranged_R_parity(corpus, exclude_e4w4=True)
    return {
        'distinct_body': distinct_body,
        'body_lags': lags,
        'body_ic34': ic34,
        'max_col_ic': col_ic,
        'resync': resync,
        'planted_anchors': {
            'H3': {'full_valid': h3_ok, 'full_R': h3_fr, 'best_sub_R': h3_br},
            'H5': {'full_valid': h5_ok, 'full_R': h5_fr, 'best_sub_R': h5_br},
            'H1': {'full_valid': h1_ok, 'full_R': h1_fr, 'best_sub_R': h1_br},
        },
        'even_max_R_excl_e4w4': par_max['even'],
        'odd_max_R_excl_e4w4': par_max['odd'],
    }


def summarize_model(runs: list[dict]) -> dict:
    def med(vals):
        s = sorted(vals)
        return s[len(s) // 2]

    n = len(runs)
    return {
        'n_seeds': n,
        'distinct_body_min_med_max': [min(r['distinct_body'] for r in runs), med([r['distinct_body'] for r in runs]), max(r['distinct_body'] for r in runs)],
        'body_lag1_max': max(r['body_lags'][0] for r in runs),
        'median_body_lags_1_4': [med([r['body_lags'][k] for r in runs]) for k in range(4)],
        'mean_body_ic34': sum(r['body_ic34'] for r in runs) / n,
        'ic34_range': [min(r['body_ic34'] for r in runs), max(r['body_ic34'] for r in runs)],
        'median_max_col_ic': med([r['max_col_ic'] for r in runs]),
        'resync_e1w1_37_50_hits': sum(1 for r in runs if r['resync']['e1w1_37_50_exact']),
        'resync_e4e5_29_32_hits': sum(1 for r in runs if r['resync']['e4e5_29_32_exact']),
        'resync_cells_min_med_max': [
            min(r['resync']['total_cells'] for r in runs),
            med([r['resync']['total_cells'] for r in runs]),
            max(r['resync']['total_cells'] for r in runs),
        ],
        'planted_H3_full_valid': sum(1 for r in runs if r['planted_anchors']['H3']['full_valid']),
        'planted_H5_full_valid': sum(1 for r in runs if r['planted_anchors']['H5']['full_valid']),
        'planted_H1_full_valid': sum(1 for r in runs if r['planted_anchors']['H1']['full_valid']),
        'planted_H3_bestR_med_max': [med([r['planted_anchors']['H3']['best_sub_R'] for r in runs]), max(r['planted_anchors']['H3']['best_sub_R'] for r in runs)],
        'planted_H5_bestR_med_max': [med([r['planted_anchors']['H5']['best_sub_R'] for r in runs]), max(r['planted_anchors']['H5']['best_sub_R'] for r in runs)],
        'planted_H1_bestR_med_max': [med([r['planted_anchors']['H1']['best_sub_R'] for r in runs]), max(r['planted_anchors']['H1']['best_sub_R'] for r in runs)],
        'joint_H3_H5_ge6': sum(
            1 for r in runs
            if r['planted_anchors']['H3']['best_sub_R'] >= 6 and r['planted_anchors']['H5']['best_sub_R'] >= 6
        ),
        'joint_all3_ge6': sum(
            1 for r in runs
            if (
                r['planted_anchors']['H3']['best_sub_R'] >= 6
                and r['planted_anchors']['H5']['best_sub_R'] >= 6
                and r['planted_anchors']['H1']['best_sub_R'] >= 6
            )
        ),
        'even_max_R_med_max': [med([r['even_max_R_excl_e4w4'] for r in runs]), max(r['even_max_R_excl_e4w4'] for r in runs)],
        'odd_max_R_med_max': [med([r['odd_max_R_excl_e4w4'] for r in runs]), max(r['odd_max_R_excl_e4w4'] for r in runs)],
    }


def main() -> None:
    t0 = time.perf_counter()
    actual_corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']
    actual_profile = evaluate_corpus(actual_corpus)
    planted_pts = {s: generate_planted_plaintexts(s) for s in SEEDS}

    models = [
        'R1_WLEN_HOMO83',
        'R2_WLEN_DIRECT37_ROT37',
        'R3a_SPACE_G_ROT37',
        'R3b_SPACE_G_ROT41',
        'R4_VOWEL_G_ROT41',
    ]

    model_summaries = {}
    model_runs = {}
    seed0_samples = {}

    for m_idx, mname in enumerate(models):
        runs = []
        for s in SEEDS:
            krng = random.Random(s * 100 + m_idx + 31)
            pt = planted_pts[s]
            if mname == 'R1_WLEN_HOMO83':
                key, ct = run_r1(pt, krng)
            elif mname == 'R2_WLEN_DIRECT37_ROT37':
                key, ct = run_r2(pt, krng)
            elif mname == 'R3a_SPACE_G_ROT37':
                key, ct = run_r3(pt, krng, stride=37)
            elif mname == 'R3b_SPACE_G_ROT41':
                key, ct = run_r3(pt, krng, stride=41)
            elif mname == 'R4_VOWEL_G_ROT41':
                key, ct = run_r4(pt, krng)
            else:
                raise ValueError(mname)
            ev = evaluate_corpus(ct)
            ev['seed'] = s
            runs.append(ev)
            if s == SEEDS[0]:
                seed0_samples[mname] = {'seed': s, 'key': key, 'ciphertext': ct}
        model_summaries[mname] = summarize_model(runs)
        model_runs[mname] = runs

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1047',
        'schema': 'right-update-trigger-screen-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'actual_corpus_profile': actual_profile,
        'model_summaries': model_summaries,
        'model_runs': model_runs,
    }
    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    (EXP_DIR / 'seed0_samples.json').write_text(
        json.dumps({'seed': SEEDS[0], 'plaintexts': planted_pts[SEEDS[0]], 'models': seed0_samples}, indent=2),
        encoding='utf-8',
    )
    print(f'N1047 DONE in {elapsed:.2f}s')


if __name__ == '__main__':
    main()
