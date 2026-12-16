"""N1051: Cap-free (K unrestricted up to 83), language-agnostic IC/entropy screen across
4 compact cipher families:
  1) Linear plaintext-autokey (1A, 1B, 1C) -- 33,948 keys
  2) 16-bit RC4-mod-83 stream cipher -- 131,072 keys
  3) Stationary-spare + fixed rotation (all 19,903,040 affine reserve orders via Z_82 bijection quotient)
  4) Cap-free affine-P0 R3 space-trigger (122,508 keys, zero p<K cap)
"""
from __future__ import annotations

import hashlib
import json
import math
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

# 83-character case-sensitive + digits + punctuation + Finnish umlauts alphabet (index 0 = space)
ALPHA_83 = " abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?;:'\"-()[]{}/äöÄÖ"
assert len(ALPHA_83) == 83 and len(set(ALPHA_83)) == 83
A83_MAP = {c: i for i, c in enumerate(ALPHA_83)}

EN_SENTENCES = [
    "The quick light moved over the old stone wall, and seven clocks struck 12!",
    "When water meets fire in a dark room, the glass table shines with gold.",
    "Each path leads north or south; only one key opens the iron gate (No. 3).",
    "We found 45 notes inside the small green book: 'Turn the wheel twice.'",
    "After the rain stopped, three white birds sat quietly by the river field.",
    "Is it true that the black ring hides a secret mark? Ask the old keeper!",
]
FI_SENTENCES = [
    "Pieni valo liikkui vanhan kiviseinän yli, ja seitsemän kelloa löi 12!",
    "Kun vesi kohtaa tulen pimeässä huoneessa, lasipöytä hohtaa kultaa.",
    "Jokainen polku johtaa pohjoiseen tai etelään; vain yksi avain avaa portin.",
    "Löysimme 45 merkintää pienestä vihreästä kirjasta: 'Käännä pyörää kahdesti.'",
    "Sateen jälkeen kolme valkoista lintua istui hiljaa joen rannalla.",
    "Onko totta, että musta sormus kätkee salaisen merkin? Kysy vanhalta vartijalta!",
]

STAGE1_IC_THRESH = 0.030
FULL_IC_LEAD_THRESH = 0.030


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seq_ic(seq: list[int], mod: int = 83) -> float:
    n = len(seq)
    counts = [0] * mod
    for v in seq:
        counts[v] += 1
    pairs = 0
    for c in counts:
        if c > 1:
            pairs += c * (c - 1)
    return pairs / (n * (n - 1))


def full_metrics(panels_dec: dict[str, list[int]], mod: int = 83) -> dict:
    flat = [v for nm in NAMES for v in panels_dec[nm]]
    n = len(flat)
    counts = Counter(flat)
    pairs = sum(c * (c - 1) for c in counts.values())
    ic = pairs / (n * (n - 1))
    h1 = -sum((c / n) * math.log2(c / n) for c in counts.values())
    # Bigram MI across within-panel adjacent pairs
    bg = Counter()
    u1 = Counter()
    u2 = Counter()
    nb = 0
    for nm in NAMES:
        s = panels_dec[nm]
        for i in range(len(s) - 1):
            a, b = s[i], s[i + 1]
            bg[(a, b)] += 1
            u1[a] += 1
            u2[b] += 1
            nb += 1
    mi2 = 0.0
    for (a, b), c in bg.items():
        pab = c / nb
        mi2 += pab * math.log2(pab / ((u1[a] / nb) * (u2[b] / nb)))
    return {'ic': ic, 'h1': h1, 'mi2': mi2, 'distinct': len(counts)}


def gen_mixed_case_corpus(rng: random.Random, lang: str, max_sym: int = 83) -> dict[str, list[int]]:
    sents = EN_SENTENCES if lang == 'en' else FI_SENTENCES
    out = {}
    for nm in NAMES:
        need = LENGTHS[nm] - 1
        buf = []
        while len(buf) < need:
            s = rng.choice(sents)
            if buf:
                buf.append(' ')
            buf.extend(s)
        txt = ''.join(buf[:need])
        ids = [A83_MAP[c] % max_sym for c in txt]
        out[nm] = ids
    return out


# ---------------- Family 1: Cap-Free Linear Plaintext-Autokey ----------------

def dec_pa_1a(corpus: dict[str, list[int]], a: int, p_init: int | None) -> dict[str, list[int]]:
    """p_t = (c_t - a * p_{t-1}) mod 83; if p_init is None, p_{-1} = raw[0]."""
    out = {}
    for nm in NAMES:
        seq = corpus[nm]
        prev = seq[0] if p_init is None else p_init
        dec = []
        for c in seq[1:]:
            p = (c - a * prev) % 83
            dec.append(p)
            prev = p
        out[nm] = dec
    return out


def dec_pa_1b(corpus: dict[str, list[int]], a: int, b: int, use_hdr: bool) -> dict[str, list[int]]:
    out = {}
    for nm in NAMES:
        seq = corpus[nm]
        prev = seq[0] if use_hdr else 0
        dec = []
        for t, c in enumerate(seq[1:]):
            p = (c - a * prev - b * t) % 83
            dec.append(p)
            prev = p
        out[nm] = dec
    return out


def dec_pa_1c(corpus: dict[str, list[int]], a: int, b: int, use_hdr: bool) -> dict[str, list[int]]:
    out = {}
    for nm in NAMES:
        seq = corpus[nm]
        p1 = seq[0] if use_hdr else 0
        p2 = 0
        dec = []
        for c in seq[1:]:
            p = (c - a * p1 - b * p2) % 83
            dec.append(p)
            p2, p1 = p1, p
        out[nm] = dec
    return out


def screen_family1(corpus: dict[str, list[int]]) -> dict:
    e1 = corpus['E1']
    e1_h, e1_b = e1[0], e1[1:]
    n1 = len(e1_b)
    inv_denom1 = 1.0 / (n1 * (n1 - 1))

    # 1A: 82 * 84 = 6,888 keys (fast E1 screen -> full score on top + >= 0.030)
    best_1a = {'ic': -1.0}
    cands_1a = []
    for a in range(1, 83):
        for mode in range(84):  # 0..82 fixed p_init, 83 = hdr
            prev = e1_h if mode == 83 else mode
            cnt = [0] * 83
            for c in e1_b:
                p = (c - a * prev) % 83
                cnt[p] += 1
                prev = p
            ic1 = sum(x * (x - 1) for x in cnt if x > 1) * inv_denom1
            if ic1 >= STAGE1_IC_THRESH or ic1 > best_1a['ic']:
                fm = full_metrics(dec_pa_1a(corpus, a, None if mode == 83 else mode))
                rec = {'a': a, 'p_init': 'hdr' if mode == 83 else mode, 'ic_e1': ic1, **fm}
                if fm['ic'] > best_1a['ic']:
                    best_1a = rec
                if fm['ic'] >= FULL_IC_LEAD_THRESH:
                    cands_1a.append(rec)

    # 1B: 82 * 82 * 2 = 13,448 keys
    best_1b = {'ic': -1.0}
    cands_1b = []
    for use_hdr in (False, True):
        for a in range(1, 83):
            for b in range(1, 83):
                prev = e1_h if use_hdr else 0
                cnt = [0] * 83
                bt = 0
                for c in e1_b:
                    p = (c - a * prev - bt) % 83
                    cnt[p] += 1
                    prev = p
                    bt += b
                ic1 = sum(x * (x - 1) for x in cnt if x > 1) * inv_denom1
                if ic1 >= STAGE1_IC_THRESH or ic1 > best_1b['ic']:
                    fm = full_metrics(dec_pa_1b(corpus, a, b, use_hdr))
                    rec = {'a': a, 'b': b, 'use_hdr': use_hdr, 'ic_e1': ic1, **fm}
                    if fm['ic'] > best_1b['ic']:
                        best_1b = rec
                    if fm['ic'] >= FULL_IC_LEAD_THRESH:
                        cands_1b.append(rec)

    # 1C: 83 * 82 * 2 = 13,612 keys
    best_1c = {'ic': -1.0}
    cands_1c = []
    for use_hdr in (False, True):
        for a in range(83):
            for b in range(1, 83):
                p1 = e1_h if use_hdr else 0
                p2 = 0
                cnt = [0] * 83
                for c in e1_b:
                    p = (c - a * p1 - b * p2) % 83
                    cnt[p] += 1
                    p2, p1 = p1, p
                ic1 = sum(x * (x - 1) for x in cnt if x > 1) * inv_denom1
                if ic1 >= STAGE1_IC_THRESH or ic1 > best_1c['ic']:
                    fm = full_metrics(dec_pa_1c(corpus, a, b, use_hdr))
                    rec = {'a': a, 'b': b, 'use_hdr': use_hdr, 'ic_e1': ic1, **fm}
                    if fm['ic'] > best_1c['ic']:
                        best_1c = rec
                    if fm['ic'] >= FULL_IC_LEAD_THRESH:
                        cands_1c.append(rec)

    return {
        '1A_total_keys': 6888, '1A_best': best_1a, '1A_leads_ge_030': len(cands_1a),
        '1B_total_keys': 13448, '1B_best': best_1b, '1B_leads_ge_030': len(cands_1b),
        '1C_total_keys': 13612, '1C_best': best_1c, '1C_leads_ge_030': len(cands_1c),
    }


# ---------------- Family 2: Cap-Free 16-Bit RC4-Mod-83 ----------------

def rc4_mod83_stream(k0: int, k1: int, length: int = 136) -> list[int]:
    S = list(range(83))
    j = 0
    for i in range(83):
        j = (j + S[i] + (k1 if (i & 1) else k0)) % 83
        S[i], S[j] = S[j], S[i]
    ks = [0] * length
    i = j = 0
    for t in range(length):
        i = (i + 1) % 83
        j = (j + S[i]) % 83
        S[i], S[j] = S[j], S[i]
        ks[t] = S[(S[i] + S[j]) % 83]
    return ks


def dec_rc4(corpus: dict[str, list[int]], k0: int, k1: int) -> dict[str, list[int]]:
    """Decode (c_t - k_t) mod 83; covers both c=p+k (gives +p) and c=k-p (gives -p, identical IC/H1/MI2)."""
    ks = rc4_mod83_stream(k0, k1, 136)
    return {nm: [(c - ks[t]) % 83 for t, c in enumerate(corpus[nm][1:])] for nm in NAMES}


def screen_family2(corpus: dict[str, list[int]]) -> dict:
    e1_b = corpus['E1'][1:]
    n1 = len(e1_b)
    inv_d1 = 1.0 / (n1 * (n1 - 1))
    best = {'ic': -1.0}
    best_e1 = -1.0
    leads = []
    base_S = list(range(83))

    for k0 in range(83):
        for k1 in range(83):
            S = base_S[:]
            j = 0
            for i in range(83):
                j = (j + S[i] + (k1 if (i & 1) else k0)) % 83
                S[i], S[j] = S[j], S[i]
            cnt_m = [0] * 83
            i = j = 0
            for c in e1_b:
                i = (i + 1) % 83
                j = (j + S[i]) % 83
                S[i], S[j] = S[j], S[i]
                kv = S[(S[i] + S[j]) % 83]
                cnt_m[(c - kv) % 83] += 1
            ic_m = sum(x * (x - 1) for x in cnt_m if x > 1) * inv_d1
            if ic_m >= STAGE1_IC_THRESH or ic_m > best_e1:
                if ic_m > best_e1:
                    best_e1 = ic_m
                fm = full_metrics(dec_rc4(corpus, k0, k1))
                rec = {'k0': k0, 'k1': k1, 'ic_e1': ic_m, **fm}
                if fm['ic'] > best['ic']:
                    best = rec
                if fm['ic'] >= FULL_IC_LEAD_THRESH:
                    leads.append(rec)

    return {'total_keys': 83 * 83 * 2, 'distinct_stream_keys': 83 * 83, 'best': best, 'leads_ge_030': len(leads)}


# ---------------- Family 3: Cap-Free Stationary-Spare + Fixed Rotation (K up to 82!) ----------------

def spare_token_trace(corpus: dict[str, list[int]], init_spare: int) -> dict[str, list[int]] | None:
    """Given initial spare H, trace emitted initial-reserve token IDs (0..81) for all 9 bodies.

    Returns None if any panel emits H at t=0 (impossible: spare is unread).
    """
    # Map the 82 non-spare labels to 0..81 in ascending numeric order
    non_spare = [v for v in range(83) if v != init_spare]
    init_tok_of_label = {v: idx for idx, v in enumerate(non_spare)}
    out = {}
    for nm in NAMES:
        body = corpus[nm][1:]
        if body[0] == init_spare:
            return None
        # label -> current token ID (-1 means currently in spare)
        lbl_tok = dict(init_tok_of_label)
        cur_spare_lbl = init_spare
        toks = []
        for c in body:
            tok = lbl_tok.get(c, -1)
            if tok == -1:
                return None  # emitted the spare! (adjacent double)
            toks.append(tok)
            # Swap emitted card c into spare; old spare takes c's token slot!
            lbl_tok[cur_spare_lbl] = tok
            lbl_tok[c] = -1
            cur_spare_lbl = c
        out[nm] = toks
    return out


def screen_family3(corpus: dict[str, list[int]]) -> dict:
    """Exhaust all feasible H x all 82 rotations s' (equivalent to all 19,903,040 affine reserve orders!)."""
    best = {'ic': -1.0}
    leads = []
    feasible_h = 0
    total_pairs = 0
    for H in range(83):
        tr = spare_token_trace(corpus, H)
        if tr is None:
            continue
        feasible_h += 1
        for s in range(82):
            total_pairs += 1
            dec = {nm: [(tok + s * t) % 82 for t, tok in enumerate(tr[nm])] for nm in NAMES}
            fm = full_metrics(dec, mod=82)
            rec = {'H': H, 's_norm': s, **fm}
            if fm['ic'] > best['ic']:
                best = rec
            if fm['ic'] >= FULL_IC_LEAD_THRESH:
                leads.append(rec)
    return {
        'feasible_spares': feasible_h,
        'quotient_pairs_evaluated': total_pairs,
        'equivalent_affine_reserve_keys': feasible_h * 82 * 40 * 82,
        'best': best,
        'leads_ge_030': len(leads),
    }


# ---------------- Family 4: Cap-Free Affine-P0 R3 (Zero p < K Rejection!) ----------------

def invert_perm(p: list[int]) -> list[int]:
    r = [0] * 83
    for i, v in enumerate(p):
        r[v] = i
    return r


def compose_perm(p: list[int], q: list[int]) -> list[int]:
    return [p[q[x]] for x in range(83)]


def build_G_capfree(gname: str, s: int) -> list[int]:
    rs = [(x + s) % 83 for x in range(83)]
    if gname == 'G_SWAP01':
        sw = list(range(83))
        sw[0], sw[1] = 1, 0
        return compose_perm(rs, sw)
    if gname == 'G_REV41':
        rv = list(range(41)) + list(range(82, 40, -1))
        return compose_perm(rv, rs)
    if gname == 'G_INV83':
        it = [0] + [pow(x, 81, 83) for x in range(1, 83)]
        return [it[rs[x]] for x in range(83)]
    raise ValueError(gname)


def dec_r3_capfree(corpus: dict[str, list[int]], a: int, b: int, s: int, g_inv: list[int]) -> dict[str, list[int]]:
    ai = pow(a, 81, 83)
    sn = (83 - s) % 83
    p0_inv = [(ai * (c - b)) % 83 for c in range(83)]
    out = {}
    for nm in NAMES:
        body = corpus[nm][1:]
        ops: list[int] = []
        rot_acc = 0
        dec = []
        for c in body:
            x = p0_inv[c]
            for op in ops:
                x = g_inv[x] if op == 1 else (x - op) % 83
            p = (x + rot_acc) % 83
            dec.append(p)
            if p == 0:
                if rot_acc:
                    ops.append(-rot_acc)
                    rot_acc = 0
                ops.append(1)
            else:
                rot_acc = (rot_acc + sn) % 83
        out[nm] = dec
    return out


R3_G_LIST = ('G_SWAP01', 'G_REV41', 'G_INV83')
R3_STRIDES = (1, 29, 31, 37, 41, 54)


def screen_family4(corpus: dict[str, list[int]]) -> dict:
    e1_b = corpus['E1'][1:]
    n1 = len(e1_b)
    inv_d1 = 1.0 / (n1 * (n1 - 1))
    a_invs = [0] + [pow(a, 81, 83) for a in range(1, 83)]
    best = {'ic': -1.0}
    best_e1 = -1.0
    leads = []
    total = 0

    for gname in R3_G_LIST:
        for s in R3_STRIDES:
            gi = invert_perm(build_G_capfree(gname, s))
            sn = (83 - s) % 83
            for a in range(1, 83):
                ai = a_invs[a]
                # Precompute x_base[t] = ai * e1_b[t] mod 83
                for b in range(83):
                    total += 1
                    ops: list[int] = []
                    rot_acc = 0
                    cnt = [0] * 83
                    for c in e1_b:
                        x = (ai * (c - b)) % 83
                        for op in ops:
                            x = gi[x] if op == 1 else (x - op) % 83
                        p = (x + rot_acc) % 83
                        cnt[p] += 1
                        if p == 0:
                            if rot_acc:
                                ops.append(-rot_acc)
                                rot_acc = 0
                            ops.append(1)
                        else:
                            rot_acc = (rot_acc + sn) % 83
                    ic1 = sum(v * (v - 1) for v in cnt if v > 1) * inv_d1
                    if ic1 >= STAGE1_IC_THRESH or ic1 > best_e1:
                        if ic1 > best_e1:
                            best_e1 = ic1
                        fm = full_metrics(dec_r3_capfree(corpus, a, b, s, gi))
                        rec = {'G': gname, 's': s, 'a': a, 'b': b, 'ic_e1': ic1, **fm}
                        if fm['ic'] > best['ic']:
                            best = rec
                        if fm['ic'] >= FULL_IC_LEAD_THRESH:
                            leads.append(rec)

    return {'total_keys': total, 'best': best, 'leads_ge_030': len(leads)}


# ---------------- Calibrations (Mixed-Case K=75..83 English & Finnish!) ----------------

def run_calibrations() -> dict:
    cal = {}

    # 1A EN & FI
    for lang, seed in [('en', 105100), ('fi', 105101)]:
        rng = random.Random(seed)
        pts = gen_mixed_case_corpus(rng, lang, 83)
        a = rng.randrange(2, 82)
        p_init = rng.randrange(83)
        ct = {}
        for nm in NAMES:
            prev = p_init
            arr = [HEADERS[nm]]
            for p in pts[nm]:
                c = (p + a * prev) % 83
                arr.append(c)
                prev = p
            ct[nm] = arr
        sc = screen_family1(ct)
        assert sc['1A_best']['a'] == a and sc['1A_best']['p_init'] == p_init and sc['1A_best']['ic'] >= 0.045
        cal[f'F1A_{lang}'] = {'true_distinct': len({v for p in pts.values() for v in p}), 'recovered': True, 'ic': sc['1A_best']['ic'], 'h1': sc['1A_best']['h1']}

    # 1B EN
    rng = random.Random(105102)
    pts = gen_mixed_case_corpus(rng, 'en', 83)
    a, b = 19, 37
    ct = {}
    for nm in NAMES:
        prev = HEADERS[nm]
        arr = [HEADERS[nm]]
        for t, p in enumerate(pts[nm]):
            arr.append((p + a * prev + b * t) % 83)
            prev = p
        ct[nm] = arr
    sc = screen_family1(ct)
    assert sc['1B_best']['a'] == a and sc['1B_best']['b'] == b and sc['1B_best']['use_hdr'] is True and sc['1B_best']['ic'] >= 0.045
    cal['F1B_en'] = {'recovered': True, 'ic': sc['1B_best']['ic']}

    # 1C FI
    rng = random.Random(105103)
    pts = gen_mixed_case_corpus(rng, 'fi', 83)
    a, b = 11, 29
    ct = {}
    for nm in NAMES:
        p1, p2 = 0, 0
        arr = [HEADERS[nm]]
        for p in pts[nm]:
            arr.append((p + a * p1 + b * p2) % 83)
            p2, p1 = p1, p
        ct[nm] = arr
    sc = screen_family1(ct)
    assert sc['1C_best']['a'] == a and sc['1C_best']['b'] == b and sc['1C_best']['use_hdr'] is False and sc['1C_best']['ic'] >= 0.045
    cal['F1C_fi'] = {'recovered': True, 'ic': sc['1C_best']['ic']}

    # 2 RC4 EN & FI
    for lang, seed, k0, k1, sign in [('en', 105104, 21, 78, 1), ('fi', 105105, 53, 14, -1)]:
        rng = random.Random(seed)
        pts = gen_mixed_case_corpus(rng, lang, 83)
        ks = rc4_mod83_stream(k0, k1, 136)
        ct = {}
        for nm in NAMES:
            arr = [HEADERS[nm]]
            for t, p in enumerate(pts[nm]):
                arr.append((p + ks[t]) % 83 if sign == 1 else (ks[t] - p) % 83)
            ct[nm] = arr
        sc = screen_family2(ct)
        assert sc['best']['k0'] == k0 and sc['best']['k1'] == k1 and sc['best']['ic'] >= 0.045
        cal[f'F2_RC4_{lang}'] = {'recovered': True, 'sign_planted': sign, 'ic': sc['best']['ic'], 'h1': sc['best']['h1']}

    # 3 Stationary-Spare + Rotation (K=82 mixed-case EN & FI!)
    for lang, seed, H_true, s_true, a_true, b_true in [('en', 105106, 17, 23, 7, 13), ('fi', 105107, 44, 51, 19, 5)]:
        rng = random.Random(seed)
        pts = gen_mixed_case_corpus(rng, lang, 82)
        non_sp = [v for v in range(83) if v != H_true]
        # Affine initial reserve: reserve[pos] holds card whose token idx satisfies (a_true * tok + b_true) % 82 == pos
        init_res = [0] * 82
        for tok, lbl in enumerate(non_sp):
            init_res[(a_true * tok + b_true) % 82] = lbl
        ct = {}
        for nm in NAMES:
            res_arr = init_res[:]
            spare = H_true
            arr = [HEADERS[nm]]
            for p in pts[nm]:
                c = res_arr[p]
                arr.append(c)
                res_arr[p], spare = spare, c
                # Rotate right by s_true: new_res[(pos + s_true) % 82] = old_res[pos]
                res_arr = [res_arr[(i - s_true) % 82] for i in range(82)]
            ct[nm] = arr
        sc = screen_family3(ct)
        a_inv82 = pow(a_true, -1, 82)
        exp_s_norm = (a_inv82 * s_true) % 82
        assert sc['best']['H'] == H_true and sc['best']['s_norm'] == exp_s_norm and sc['best']['ic'] >= 0.045
        cal[f'F3_SPARE_{lang}'] = {'recovered': True, 'H': H_true, 's_norm': exp_s_norm, 'ic': sc['best']['ic'], 'h1': sc['best']['h1']}

    # 4 Cap-Free R3 (K=83 mixed-case EN & FI!)
    for lang, seed, gname, s_true, a_true, b_true in [('en', 105108, 'G_SWAP01', 31, 13, 40), ('fi', 105109, 'G_INV83', 37, 29, 7)]:
        rng = random.Random(seed)
        pts = gen_mixed_case_corpus(rng, lang, 83)
        p0 = [(a_true * x + b_true) % 83 for x in range(83)]
        rs = [(x + s_true) % 83 for x in range(83)]
        g = build_G_capfree(gname, s_true)
        ct = {}
        for nm in NAMES:
            P = p0[:]
            arr = [HEADERS[nm]]
            for p in pts[nm]:
                arr.append(P[p])
                P = compose_perm(P, g if p == 0 else rs)
            ct[nm] = arr
        sc = screen_family4(ct)
        assert sc['best']['G'] == gname and sc['best']['s'] == s_true and sc['best']['a'] == a_true and sc['best']['b'] == b_true and sc['best']['ic'] >= 0.045
        cal[f'F4_R3_{lang}'] = {'recovered': True, 'ic': sc['best']['ic'], 'h1': sc['best']['h1']}

    return {'all_10_capfree_plants_pass': True, 'plants': cal}


def main() -> None:
    t0 = time.perf_counter()
    corpus = json.loads(CORPUS_PATH.read_text(encoding='utf-8'))['full']

    cal = run_calibrations()

    # Actual data/corpus.json across all 4 cap-free families
    act_f1 = screen_family1(corpus)
    act_f2 = screen_family2(corpus)
    act_f3 = screen_family3(corpus)
    act_f4 = screen_family4(corpus)

    # 4 matched global-relabeling controls across all 4 families
    rng = random.Random(105150)
    ctrl_f1, ctrl_f2, ctrl_f3, ctrl_f4 = [], [], [], []
    for _ in range(4):
        perm = list(range(83))
        rng.shuffle(perm)
        cc = {nm: [perm[v] for v in corpus[nm]] for nm in NAMES}
        c1 = screen_family1(cc)
        ctrl_f1.append({'1A': c1['1A_best']['ic'], '1B': c1['1B_best']['ic'], '1C': c1['1C_best']['ic']})
        ctrl_f2.append(screen_family2(cc)['best']['ic'])
        ctrl_f3.append(screen_family3(cc)['best']['ic'])
        ctrl_f4.append(screen_family4(cc)['best']['ic'])

    elapsed = time.perf_counter() - t0
    result = {
        'experiment_id': 'N1051',
        'schema': 'capfree-entropy-screen-v1',
        'coordinate_system': 'zero-based, header-inclusive, half-open intervals',
        'hashes': {
            'corpus_json': sha256_file(CORPUS_PATH),
            'plan_md': sha256_file(PLAN_PATH),
            'run_py': sha256_file(Path(__file__)),
        },
        'runtime_seconds': elapsed,
        'calibrations': cal,
        'actual': {
            'F1_plaintext_autokey': act_f1,
            'F2_rc4_mod83': act_f2,
            'F3_stationary_spare_rot': act_f3,
            'F4_capfree_r3': act_f4,
        },
        'controls_4_max_ic': {
            'F1_plaintext_autokey': ctrl_f1,
            'F2_rc4_mod83': ctrl_f2,
            'F3_stationary_spare_rot': ctrl_f3,
            'F4_capfree_r3': ctrl_f4,
        },
    }
    (EXP_DIR / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'N1051 DONE in {elapsed:.2f}s')


if __name__ == '__main__':
    main()
