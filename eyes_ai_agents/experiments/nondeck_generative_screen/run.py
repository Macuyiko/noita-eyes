"""N1046: Generative fingerprint screen of 8 compact non-deck authorable ciphers on 0..82.

No actual-corpus key fitting, optimization, or plaintext claims. Tests whether compact,
100%-reversible non-deck ciphers can jointly reproduce the observed structural profile
of data/corpus.json (flat IC34, lag1=0 + short-lag shape, zero periodic column-IC,
exact post-divergence literal re-syncs, and planted shifted non-literal isomorphs).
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

# Fixed frequency-balanced 83-symbol homophone pool sizes over 37 chars (every pool >= 2):
# ' ': 4, 'e,t,a,o,i,n,s': 3 each (21), remaining 29 chars: 2 each (58) -> total = 83
POOL_SIZES = {c: 2 for c in ALPHABET}
POOL_SIZES[' '] = 4
for _c in 'etaoins':
    POOL_SIZES[_c] = 3
assert sum(POOL_SIZES.values()) == 83

# Realistic 37-char English-like word list (no Noita cribs; synthetic prose generator)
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

SEEDS = list(range(104600, 104616))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_homophone_tables(rng: random.Random) -> tuple[list[list[int]], list[int]]:
    """Build random disjoint pools (len >= 2 per char) summing to 83 and inverse owner table."""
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
    assert pos == 83 and all(o >= 0 for o in owner)
    return pools, owner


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
    """Return (p o q)[x] = p[q[x]]."""
    return [p[q[x]] for x in range(len(p))]


def gen_prose(rng: random.Random, length: int) -> list[int]:
    """Generate a natural 37-char English-word string of exact length."""
    parts = []
    cur = 0
    while cur < length:
        w = rng.choice(WORDS_GEN)
        if parts:
            parts.append(' ')
            cur += 1
        parts.append(w)
        cur += len(w)
    s = ''.join(parts)[:length]
    return [CHAR_TO_ID[c] for c in s]


def generate_planted_plaintexts(seed: int) -> dict[str, list[int]]:
    """Generate 9 panel body plaintexts (lengths[p]-1) with exact observed prefix/burst/H3/H5/H1 layout.

    Returns body-indexed arrays (index 0 corresponds to canonical position 1).
    """
    rng = random.Random(seed)
    # Build base prose for each panel
    bodies = {p: gen_prose(rng, LENGTHS[p] - 1) for p in NAMES}

    # 1. Nested shared openings (body indices = canonical - 1):
    # All 9 share [0:2) (canon [1:3))
    common_0_2 = gen_prose(rng, 2)
    # Group A (E1, W1, E2) share [0:24) (canon [1:25))
    grp_a = common_0_2 + gen_prose(rng, 22)
    for p in ('E1', 'W1', 'E2'):
        bodies[p][0:24] = grp_a[:]
    # Ensure canon pos 25 (body 24) differs across E1, W1, E2
    w4_e1 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_A)]
    w4_w1 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    while any(a == b for a, b in zip(w4_e1, w4_w1)):
        w4_w1 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    # E1 vs W1: distinct 4-char at canon [25:29) (body [24:28)), equal [29:33) (body [28:32)),
    # distinct 4-char at canon [33:37) (body [32:36)), equal [37:50) (body [36:49))
    bodies['E1'][24:28] = w4_e1
    bodies['W1'][24:28] = w4_w1
    # Make sure body[23] is space and body[28] is space so [24:28) is a clean 4-char word!
    # Wait: keep grp_a[23] = space for all of E1/W1/E2; set shared [28:32) = ' ' + 2-char + ' '
    shared_28_32 = [SPACE_ID] + [CHAR_TO_ID[c] for c in rng.choice(WORDS_2_A)] + [SPACE_ID]
    bodies['E1'][23] = bodies['W1'][23] = bodies['E2'][23] = SPACE_ID
    bodies['E1'][28:32] = bodies['W1'][28:32] = shared_28_32[:]
    w4_e1_2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_A)]
    w4_w1_2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    while any(a == b for a, b in zip(w4_e1_2, w4_w1_2)):
        w4_w1_2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    bodies['E1'][32:36] = w4_e1_2
    bodies['W1'][32:36] = w4_w1_2
    # Equal canon [37:50) (body [36:49)), starting with space
    shared_36_49 = [SPACE_ID] + gen_prose(rng, 12)
    bodies['E1'][36:49] = bodies['W1'][36:49] = shared_36_49[:]
    # Ensure E2 diverges at body 24
    while bodies['E2'][24] in (bodies['E1'][24], bodies['W1'][24]):
        bodies['E2'][24] = rng.randrange(1, 27)

    # Group B (W2, E3, W3, E4, W4, E5) share canon [1:6) (body [0:5))
    grp_b_0_5 = common_0_2 + gen_prose(rng, 3)
    while grp_b_0_5[2] == grp_a[2]:
        grp_b_0_5[2] = rng.randrange(1, 27)
    for p in ('W2', 'E3', 'W3', 'E4', 'W4', 'E5'):
        bodies[p][0:5] = grp_b_0_5[:]
    # E3, E4, W4, E5 share canon [1:10) (body [0:9))
    grp_b2 = grp_b_0_5 + gen_prose(rng, 4)
    for p in ('E3', 'E4', 'W4', 'E5'):
        bodies[p][0:9] = grp_b2[:]
    # E4, W4, E5 share canon [1:21) (body [0:20))
    grp_b3 = grp_b2 + gen_prose(rng, 11)
    grp_b3[19] = SPACE_ID
    for p in ('E4', 'W4', 'E5'):
        bodies[p][0:20] = grp_b3[:]
    # E4 vs E5 distinct bursts: canon [21:25) (body [20:24)), equal [25:28) (body [24:27)),
    # distinct 1-char at canon 28 (body 27), equal [29:32) (body [28:31)),
    # distinct [32:35) (body [31:34)), equal 35 (body 34), distinct [36:38) (body [35:37)), equal [38:41) (body [37:40))
    e4_w4 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_A)]
    e5_w4 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    while any(a == b for a, b in zip(e4_w4, e5_w4)):
        e5_w4 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_4_B)]
    bodies['E4'][20:24] = e4_w4
    bodies['E5'][20:24] = e5_w4
    bodies['E4'][24:27] = bodies['E5'][24:27] = [SPACE_ID, CHAR_TO_ID['a'], CHAR_TO_ID['t']]
    # Single-char non-space edit at body 27 (canon 28)
    bodies['E4'][27] = CHAR_TO_ID['s']
    bodies['E5'][27] = CHAR_TO_ID['m']
    bodies['E4'][28:31] = bodies['E5'][28:31] = [SPACE_ID, CHAR_TO_ID['i'], CHAR_TO_ID['n']]
    e4_w3 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_3_A)]
    e5_w3 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_3_B)]
    bodies['E4'][31:34] = e4_w3
    bodies['E5'][31:34] = e5_w3
    bodies['E4'][34] = bodies['E5'][34] = SPACE_ID
    e4_w2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_2_A)]
    e5_w2 = [CHAR_TO_ID[c] for c in rng.choice(WORDS_2_B)]
    bodies['E4'][35:37] = e4_w2
    bodies['E5'][35:37] = e5_w2
    bodies['E4'][37:40] = bodies['E5'][37:40] = [SPACE_ID, CHAR_TO_ID['t'], CHAR_TO_ID['o']]

    # 2. Plant repeated plaintext passages at exact observed coordinates:
    # H5: W1[29:57) == E2[34:62) -> body W1[28:56) == E2[33:61)
    bodies['E2'][33:61] = bodies['W1'][28:56][:]
    # H1: E2[39:71) == E2[74:106) -> body E2[38:70) == E2[73:105)
    # Note: E2[38:61) already equals W1[33:56), so H1 & H5 overlap consistently!
    bodies['E2'][73:105] = bodies['E2'][38:70][:]
    # H3: E4[68:102) == W4[71:105) -> body E4[67:101) == W4[70:104)
    h3_phrase = [SPACE_ID] + gen_prose(rng, 33)
    bodies['E4'][67:101] = h3_phrase[:]
    bodies['W4'][70:104] = h3_phrase[:]

    return bodies


# ---------------- 8 Compact Reversible Cipher Implementations ----------------

def make_enigma_key(rng: random.Random) -> dict:
    r1 = random_perm(rng, 83)
    r2 = random_perm(rng, 83)
    # Involution reflector on 83: 41 disjoint pairs + 1 fixed point
    order = random_perm(rng, 83)
    ref = [0] * 83
    for i in range(0, 82, 2):
        a, b = order[i], order[i + 1]
        ref[a] = b
        ref[b] = a
    ref[order[82]] = order[82]
    pools, owner = make_homophone_tables(rng)
    return {
        'R1': r1, 'R1_inv': invert_perm(r1),
        'R2': r2, 'R2_inv': invert_perm(r2),
        'Ref': ref, 'pools': pools, 'owner': owner,
    }


def enigma_perm_at(key: dict, t: int, x: int) -> int:
    r1_pos = t % 83
    r2_pos = (t // 19) % 83
    y = (key['R1'][(x + r1_pos) % 83] - r1_pos) % 83
    y = (key['R2'][(y + r2_pos) % 83] - r2_pos) % 83
    y = key['Ref'][y]
    y = (key['R2_inv'][(y + r2_pos) % 83] - r2_pos) % 83
    y = (key['R1_inv'][(y + r1_pos) % 83] - r1_pos) % 83
    return y


def enc_dec_enigma(bodies: dict[str, list[int]], key: dict, anti_double: bool) -> dict[str, list[int]]:
    pools, owner = key['pools'], key['owner']
    out = {}
    for name in NAMES:
        pt = bodies[name]
        ct = []
        prev_c = -1
        for t, p in enumerate(pt):
            pl = pools[p]
            idx = t % len(pl)
            c = enigma_perm_at(key, t, pl[idx])
            if anti_double and c == prev_c:
                c = enigma_perm_at(key, t, pl[(idx + 1) % len(pl)])
            ct.append(c)
            prev_c = c
        # Exact inverse verification
        dec = [owner[enigma_perm_at(key, t, c)] for t, c in enumerate(ct)]
        assert dec == pt, f'Enigma decode mismatch on {name}'
        out[name] = [HEADERS[name]] + ct
    return out


def make_rc4_key(rng: random.Random) -> dict:
    raw_k = [rng.randrange(83) for _ in range(16)]
    S = list(range(83))
    j = 0
    for i in range(83):
        j = (j + S[i] + raw_k[i % len(raw_k)]) % 83
        S[i], S[j] = S[j], S[i]
    # Generate 150-step PRGA stream
    ks = []
    i = j = 0
    for _ in range(150):
        i = (i + 1) % 83
        j = (j + S[i]) % 83
        S[i], S[j] = S[j], S[i]
        ks.append(S[(S[i] + S[j]) % 83])
    pools, owner = make_homophone_tables(rng)
    return {'raw_k': raw_k, 'ks': ks, 'pools': pools, 'owner': owner}


def enc_dec_rc4(bodies: dict[str, list[int]], key: dict) -> dict[str, list[int]]:
    ks, pools, owner = key['ks'], key['pools'], key['owner']
    out = {}
    for name in NAMES:
        pt = bodies[name]
        ct = []
        prev_c = -1
        for t, p in enumerate(pt):
            pl = pools[p]
            idx = t % len(pl)
            c = (pl[idx] + ks[t]) % 83
            if c == prev_c:
                c = (pl[(idx + 1) % len(pl)] + ks[t]) % 83
            ct.append(c)
            prev_c = c
        dec = [owner[(c - ks[t]) % 83] for t, c in enumerate(ct)]
        assert dec == pt, f'RC4 decode mismatch on {name}'
        out[name] = [HEADERS[name]] + ct
    return out


def make_trig_key(rng: random.Random) -> dict:
    p0 = random_perm(rng, 83)
    g0 = random_perm(rng, 83)
    g1 = random_perm(rng, 83)
    # Ensure non-commutation
    while compose_perm(g0, g1) == compose_perm(g1, g0):
        g1 = random_perm(rng, 83)
    pools, owner = make_homophone_tables(rng)
    return {'P0': p0, 'G0': g0, 'G1': g1, 'pools': pools, 'owner': owner}


def enc_dec_trig_right(bodies: dict[str, list[int]], key: dict, selector_mode: str) -> dict[str, list[int]]:
    """Space-triggered non-commuting RIGHT-update P <- P o G_{prev_p % 2}."""
    p0, g0, g1 = key['P0'], key['G0'], key['G1']
    pools, owner = key['pools'], key['owner']
    out = {}
    for name in NAMES:
        pt = bodies[name]
        P = p0[:]
        rr = [0] * 37
        w_pos = 0
        prev_p = 0
        prev_c = -1
        ct = []
        for p in pt:
            pl = pools[p]
            if selector_mode == 'wpos':
                idx = w_pos % len(pl)
            else:
                idx = rr[p] % len(pl)
                rr[p] += 1
            c = P[pl[idx]]
            if c == prev_c:
                c = P[pl[(idx + 1) % len(pl)]]
            ct.append(c)
            prev_c = c
            if p == SPACE_ID:
                P = compose_perm(P, g0 if (prev_p % 2 == 0) else g1)
                w_pos = 0
            else:
                w_pos += 1
            prev_p = p

        # Exact inverse verification (knows only key + ct!)
        P_dec = p0[:]
        prev_p_dec = 0
        dec = []
        for c in ct:
            invP = invert_perm(P_dec)
            u = invP[c]
            p = owner[u]
            dec.append(p)
            if p == SPACE_ID:
                P_dec = compose_perm(P_dec, g0 if (prev_p_dec % 2 == 0) else g1)
            prev_p_dec = p
        assert dec == pt, f'TrigRight({selector_mode}) decode mismatch on {name}'
        out[name] = [HEADERS[name]] + ct
    return out


def make_fmem_key(rng: random.Random) -> dict:
    sbox = random_perm(rng, 83)
    pools, owner = make_homophone_tables(rng)
    return {'S': sbox, 'S_inv': invert_perm(sbox), 'pools': pools, 'owner': owner}


def enc_dec_fmem(bodies: dict[str, list[int]], key: dict) -> dict[str, list[int]]:
    """Self-synchronizing m=2 nonlinear plaintext-window S-box."""
    S, S_inv = key['S'], key['S_inv']
    pools, owner = key['pools'], key['owner']
    out = {}
    for name in NAMES:
        pt = bodies[name]
        ct = []
        p_m2, p_m1 = 0, 0
        w_pos = 0
        prev_c = -1
        for p in pt:
            h = (37 * p_m2 + p_m1) % 83
            pl = pools[p]
            idx = w_pos % len(pl)
            c = S[(pl[idx] + h) % 83]
            if c == prev_c:
                c = S[(pl[(idx + 1) % len(pl)] + h) % 83]
            ct.append(c)
            prev_c = c
            w_pos = 0 if p == SPACE_ID else (w_pos + 1)
            p_m2, p_m1 = p_m1, p

        # Exact inverse
        dec = []
        d_m2, d_m1 = 0, 0
        for c in ct:
            h = (37 * d_m2 + d_m1) % 83
            u = (S_inv[c] - h) % 83
            p = owner[u]
            dec.append(p)
            d_m2, d_m1 = d_m1, p
        assert dec == pt, f'FiniteMem decode mismatch on {name}'
        out[name] = [HEADERS[name]] + ct
    return out


def make_feistel_key(rng: random.Random) -> dict:
    f1 = random_perm(rng, 83)
    f2 = random_perm(rng, 83)
    f3 = random_perm(rng, 83)
    stail = random_perm(rng, 83)
    pools, owner = make_homophone_tables(rng)
    return {'F1': f1, 'F2': f2, 'F3': f3, 'Stail': stail, 'Stail_inv': invert_perm(stail), 'pools': pools, 'owner': owner}


def feistel_enc_pair(u0: int, u1: int, blk: int, key: dict) -> tuple[int, int]:
    L, R = u0, u1
    L, R = R, (L + key['F1'][(R + blk) % 83]) % 83
    L, R = R, (L + key['F2'][(R + 2 * blk + 7) % 83]) % 83
    L, R = R, (L + key['F3'][(R + 3 * blk + 19) % 83]) % 83
    return L, R


def feistel_dec_pair(c0: int, c1: int, blk: int, key: dict) -> tuple[int, int]:
    L, R = c0, c1
    L, R = (R - key['F3'][(L + 3 * blk + 19) % 83]) % 83, L
    L, R = (R - key['F2'][(L + 2 * blk + 7) % 83]) % 83, L
    L, R = (R - key['F1'][(L + blk) % 83]) % 83, L
    return L, R


def enc_dec_feistel(bodies: dict[str, list[int]], key: dict) -> dict[str, list[int]]:
    pools, owner = key['pools'], key['owner']
    St, St_inv = key['Stail'], key['Stail_inv']
    out = {}
    for name in NAMES:
        pt = bodies[name]
        ct = []
        prev_c = -1
        n = len(pt)
        for k in range(0, n - 1, 2):
            blk = k // 2
            pl0, pl1 = pools[pt[k]], pools[pt[k + 1]]
            chosen = None
            for u0 in pl0:
                for u1 in pl1:
                    c0, c1 = feistel_enc_pair(u0, u1, blk, key)
                    if c0 != prev_c and c0 != c1:
                        chosen = (c0, c1)
                        break
                if chosen is not None:
                    break
            if chosen is None:
                chosen = feistel_enc_pair(pl0[0], pl1[0], blk, key)
            ct.extend(chosen)
            prev_c = chosen[1]
        if n % 2 == 1:
            pl = pools[pt[-1]]
            c = St[(pl[0] + n) % 83]
            if c == prev_c:
                c = St[(pl[1] + n) % 83]
            ct.append(c)

        # Exact inverse
        dec = []
        for k in range(0, n - 1, 2):
            u0, u1 = feistel_dec_pair(ct[k], ct[k + 1], k // 2, key)
            dec.extend((owner[u0], owner[u1]))
        if n % 2 == 1:
            u = (St_inv[ct[-1]] - n) % 83
            dec.append(owner[u])
        assert dec == pt, f'Feistel decode mismatch on {name}'
        out[name] = [HEADERS[name]] + ct
    return out


def make_pos_step_key(rng: random.Random) -> dict:
    p0 = random_perm(rng, 83)
    g0 = random_perm(rng, 83)
    g1 = random_perm(rng, 83)
    while compose_perm(g0, g1) == compose_perm(g1, g0):
        g1 = random_perm(rng, 83)
    # Fixed aperiodic LFSR-driven schedule (x^7 + x^6 + 1, period 127) stepping ~1/5 of positions
    state = rng.randrange(1, 128)
    sched = []
    for _ in range(150):
        bit = ((state >> 6) ^ (state >> 5)) & 1
        state = ((state << 1) | bit) & 0x7F
        # Step on ~1/5 positions (when state % 5 == 0); choose G0 or G1 by parity of state
        if state % 5 == 0:
            sched.append(state & 1)
        else:
            sched.append(-1)
    pools, owner = make_homophone_tables(rng)
    return {'P0': p0, 'G0': g0, 'G1': g1, 'sched': sched, 'pools': pools, 'owner': owner}


def enc_dec_pos_step(bodies: dict[str, list[int]], key: dict) -> dict[str, list[int]]:
    p0, g0, g1, sched = key['P0'], key['G0'], key['G1'], key['sched']
    pools, owner = key['pools'], key['owner']
    # Precompute P_t for t=0..140
    P_list = [p0[:]]
    P_inv_list = [invert_perm(p0)]
    P = p0[:]
    for t in range(140):
        st = sched[t]
        if st == 0:
            P = compose_perm(P, g0)
        elif st == 1:
            P = compose_perm(P, g1)
        P_list.append(P[:])
        P_inv_list.append(invert_perm(P))

    out = {}
    for name in NAMES:
        pt = bodies[name]
        ct = []
        w_pos = 0
        prev_c = -1
        for t, p in enumerate(pt):
            P_t = P_list[t]
            pl = pools[p]
            idx = w_pos % len(pl)
            c = P_t[pl[idx]]
            if c == prev_c:
                c = P_t[pl[(idx + 1) % len(pl)]]
            ct.append(c)
            prev_c = c
            w_pos = 0 if p == SPACE_ID else (w_pos + 1)
        dec = [owner[P_inv_list[t][c]] for t, c in enumerate(ct)]
        assert dec == pt, f'PosStep decode mismatch on {name}'
        out[name] = [HEADERS[name]] + ct
    return out


# ---------------- Evaluation Metrics ----------------

def measure_lags(corpus: dict[str, list[int]]) -> list[int]:
    lags = [0, 0, 0, 0]
    for name in NAMES:
        seq = corpus[name]
        n = len(seq)
        for k in range(1, 5):
            lags[k - 1] += sum(1 for i in range(n - k) if seq[i] == seq[i + k])
    return lags


def measure_ic34(corpus: dict[str, list[int]]) -> float:
    denom = 34 * 33 / 2
    vals = []
    for name in NAMES:
        seq = corpus[name]
        for i in range(len(seq) - 34 + 1):
            c = Counter(seq[i:i + 34])
            vals.append(sum(v * (v - 1) // 2 for v in c.values()) / denom)
    return sum(vals) / len(vals)


def measure_max_col_ic(corpus: dict[str, list[int]], d_max: int = 60) -> float:
    """Body-only per-panel Friedman column-IC maximum across periods d=2..60 (N779 metric)."""
    best = 0.0
    for d in range(2, d_max + 1):
        matches = 0
        pairs = 0
        for name in NAMES:
            body = corpus[name][1:]
            n = len(body)
            for col in range(d):
                cnt = Counter(body[col::d])
                m = sum(cnt.values())
                if m >= 2:
                    pairs += m * (m - 1) // 2
                    matches += sum(v * (v - 1) // 2 for v in cnt.values())
        if pairs > 0:
            ic = matches / pairs
            if ic > best:
                best = ic
    return best


def measure_resyncs(corpus: dict[str, list[int]]) -> dict:
    e1w1_exact13 = (corpus['E1'][37:50] == corpus['W1'][37:50])
    e1w1_exact4 = (corpus['E1'][29:33] == corpus['W1'][29:33])
    e4e5_exact3_after28 = (corpus['E4'][29:32] == corpus['E5'][29:32])
    e4e5_exact3_25 = (corpus['E4'][25:28] == corpus['E5'][25:28])
    total_runs = 0
    total_cells = 0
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
    """Return (full_valid_deranged, full_R_or_0, best_subwindow_deranged_R)."""
    assert len(a) == len(b)
    n = len(a)
    # Full span check
    fwd, bwd = {}, {}
    full_ok = True
    for x, y in zip(a, b):
        if x == y or (x in fwd and fwd[x] != y) or (y in bwd and bwd[y] != x):
            full_ok = False
            break
        fwd[x] = y
        bwd[y] = x
    full_r = (n - len(fwd)) if full_ok else 0

    # Best deranged subwindow R along this exact aligned slice
    last_a, last_b = {}, {}
    cnt_a = {}
    dist = 0
    l = 0
    best_r = 0
    for r in range(n):
        va, vb = a[r], b[r]
        if va == vb:
            cnt_a.clear()
            dist = 0
            l = r + 1
            last_a[va] = r
            last_b[vb] = r
            continue
        new_l = l
        if va in last_a and last_a[va] >= new_l and b[last_a[va]] != vb:
            new_l = last_a[va] + 1
        if vb in last_b and last_b[vb] >= new_l and a[last_b[vb]] != va:
            new_l = last_b[vb] + 1
        while l < new_l:
            ov = a[l]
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
        cur_r = (r - l + 1) - dist
        if cur_r > best_r:
            best_r = cur_r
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
    distinct = len({v for seq in corpus.values() for v in seq})
    lags = measure_lags(corpus)
    ic34 = measure_ic34(corpus)
    col_ic = measure_max_col_ic(corpus)
    resync = measure_resyncs(corpus)
    h3_ok, h3_fr, h3_br = best_deranged_R_in_slice(corpus['E4'][68:102], corpus['W4'][71:105])
    h5_ok, h5_fr, h5_br = best_deranged_R_in_slice(corpus['W1'][29:57], corpus['E2'][34:62])
    h1_ok, h1_fr, h1_br = best_deranged_R_in_slice(corpus['E2'][39:71], corpus['E2'][74:106])
    par_max = max_deranged_R_parity(corpus, exclude_e4w4=True)
    return {
        'distinct': distinct,
        'lags': lags,
        'ic34': ic34,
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
        'reversible_pass': f'{n}/{n}',
        'distinct_min_med_max': [min(r['distinct'] for r in runs), med([r['distinct'] for r in runs]), max(r['distinct'] for r in runs)],
        'lag1_max': max(r['lags'][0] for r in runs),
        'median_lags_1_4': [med([r['lags'][k] for r in runs]) for k in range(4)],
        'mean_ic34': sum(r['ic34'] for r in runs) / n,
        'ic34_range': [min(r['ic34'] for r in runs), max(r['ic34'] for r in runs)],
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

    # Pre-generate the 16 shared planted plaintext corpora (same inputs across all 8 models!)
    planted_pts = {s: generate_planted_plaintexts(s) for s in SEEDS}

    models = [
        'M1a_ENIGMA_NO_FB',
        'M1b_ENIGMA_SKIP',
        'M2_RC4_MOD83',
        'M3a_TRIG_RIGHT_WPOS',
        'M3b_TRIG_RIGHT_RR',
        'M4a_FINITE_MEM_SBOX',
        'M5_FEISTEL_PAIR',
        'M6_POS_NONABELIAN_STEP',
    ]

    model_results = {}
    sample_seed0_artifacts = {}

    for m_idx, mname in enumerate(models):
        runs = []
        for s in SEEDS:
            krng = random.Random(s * 100 + m_idx + 17)
            pt = planted_pts[s]
            if mname == 'M1a_ENIGMA_NO_FB':
                key = make_enigma_key(krng)
                ct = enc_dec_enigma(pt, key, anti_double=False)
            elif mname == 'M1b_ENIGMA_SKIP':
                key = make_enigma_key(krng)
                ct = enc_dec_enigma(pt, key, anti_double=True)
            elif mname == 'M2_RC4_MOD83':
                key = make_rc4_key(krng)
                ct = enc_dec_rc4(pt, key)
            elif mname == 'M3a_TRIG_RIGHT_WPOS':
                key = make_trig_key(krng)
                ct = enc_dec_trig_right(pt, key, selector_mode='wpos')
            elif mname == 'M3b_TRIG_RIGHT_RR':
                key = make_trig_key(krng)
                ct = enc_dec_trig_right(pt, key, selector_mode='rr')
            elif mname == 'M4a_FINITE_MEM_SBOX':
                key = make_fmem_key(krng)
                ct = enc_dec_fmem(pt, key)
            elif mname == 'M5_FEISTEL_PAIR':
                key = make_feistel_key(krng)
                ct = enc_dec_feistel(pt, key)
            elif mname == 'M6_POS_NONABELIAN_STEP':
                key = make_pos_step_key(krng)
                ct = enc_dec_pos_step(pt, key)
            else:
                raise ValueError(mname)

            ev = evaluate_corpus(ct)
            ev['seed'] = s
            runs.append(ev)
            if s == SEEDS[0]:
                sample_seed0_artifacts[mname] = {
                    'seed': s,
                    'key': key,
                    'ciphertext': ct,
                }

        model_results[mname] = {
            'summary': summarize_model(runs),
            'runs': runs,
        }

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1046',
        'schema': 'nondeck-generative-screen-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'actual_corpus_profile': actual_profile,
        'model_summaries': {m: model_results[m]['summary'] for m in models},
        'model_runs': {m: model_results[m]['runs'] for m in models},
    }

    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    # Save seed-0 plaintexts + keys + ciphertexts for independent roundtrip audit
    (EXP_DIR / 'seed0_samples.json').write_text(
        json.dumps({'seed': SEEDS[0], 'plaintexts': planted_pts[SEEDS[0]], 'models': sample_seed0_artifacts}, indent=2),
        encoding='utf-8',
    )
    print(f'N1046 complete in {elapsed:.2f}s')
    print('Actual:', json.dumps(actual_profile))
    for m in models:
        sm = model_results[m]['summary']
        print(
            f"{m:24s} | lag1={sm['lag1_max']:2d} lags={sm['median_lags_1_4']} "
            f"IC34={sm['mean_ic34']:.5f} colIC={sm['median_max_col_ic']:.4f} "
            f"resync(13/3)={sm['resync_e1w1_37_50_hits']:2d}/{sm['resync_e4e5_29_32_hits']:2d} "
            f"H3/H5/H1_med={[sm['planted_H3_bestR_med_max'][0], sm['planted_H5_bestR_med_max'][0], sm['planted_H1_bestR_med_max'][0]]} "
            f"joint3={sm['joint_all3_ge6']:2d}/16 even/odd={sm['even_max_R_med_max'][0]}/{sm['odd_max_R_med_max'][0]}"
        )


if __name__ == '__main__':
    main()
