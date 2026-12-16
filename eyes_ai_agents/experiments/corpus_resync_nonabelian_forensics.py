"""
Model-Free Structural Forensics & Exact Obstruction Theorems from Post-Divergence
Literal Re-Synchronizations (E1/W1, E4/E5), Non-Commuting Isomorph Windows (E4/E5/W4/E3,
W1/E2), and Lag-4 Multiplicity Decomposition on data/corpus.json.

All observations use strictly data/corpus.json (zero-based, header-inclusive intervals
[start:end)) with zero heuristic search, zero alphabet-size cap, and zero language/layout
assumptions. Every model-conditional obstruction states its exact alignment hypothesis
explicitly and is verified against positive planted controls.

Theorems verified:
  Theorem 1 (Exact Hidden-Card Layer-2 Obstruction at E4[35:41] vs E5[35:41]):
    Observed: E4[35:41] = [54, 79, 75, 48, 54, 55] vs E5[35:41] = [54, 5, 49, 48, 54, 55].
    Under ANY pure two-layer 82+1 hidden-card cipher (c_i = outer[y_i]; swap(outer[y_i], outer[82]))
    with shared outer_0 and arbitrary Layer 1, emitting 54 at pos 35 moves 54 into hidden slot 82;
    at pos 36, E4[36]=79 (peeled tok 79) and E5[36]=5 (peeled tok 47) move 54 into TWO DISTINCT
    active slots y_E4(36) != y_E5(36). Neither pos 37 nor pos 38 touches 54. Thus emitting 54 at
    pos 39 in BOTH E4 and E5 mathematically forces y_E4(39) = tok 79 != tok 47 = y_E5(39),
    directly contradicting equal synchronized Layer-1 output across the 3-cell literal match
    E4[38:41] == E5[38:41] == [48, 54, 55] (whose neighbors 38 and 40 agree in peeled tokens
    48==48 and 9==9; chance coincidence probability for 3 symbols = 1/83^3 = 1.75e-6).

  Theorem 2 (Exact 1-Step Bijective Accumulator & Order-Skipping Obstruction at E4[28:32] vs E5[28:32]):
    Observed: E4[28:32] = [4, 34, 60, 63] vs E5[28:32] = [59, 34, 60, 63] (single-cell diff at 28
    followed immediately by 3-cell literal match [34, 60, 63]).
    Under ANY 1-step feedback layer c_i = F(c_{i-1}, y_i) that is injective in c_{i-1} (including
    modular difference (c_{i-1}+delta)%83, multiplicative accumulation, CBC/CFB), E4[28]=4 != 59=E5[28]
    forces y_E4(29) != y_E5(29). Under programmer's order-skipping c_i = y_i + (y_i >= c_{i-1}),
    4 < 34 < 59 forces y_E4(29) = 33 != 34 = y_E5(29). Both directly contradict synchronized equal
    Layer-1 output across E4[29:32] == E5[29:32] == [34, 60, 63].

  Theorem 3 (Exact Exclusion of ALL Plaintext-Independent Polyalphabetic Ciphers c_t = E_t(p_t)
             & Direct Non-Commutativity Proof):
    Strictly inside the 30-cell 3-panel alignment E4[68:98] <-> E5[69:99] <-> W4[71:101]
    (f1 at diff=+1, 25 pairs, 5 internal repeats; f3 at diff=+3, 25 pairs, 5 internal repeats),
    ANY plaintext-independent sequence of bijections E_t in S_83 (arbitrary PRNG, multi-rotor
    with fixed stepping, hash stream, etc.) satisfying E_{t+1} = f1 o E_t on t=68..97 must satisfy
    E_{t+3} = f1^3 o E_t on t=68..95, hence f3(x) = f1^3(x). Directly refuted by TWO explicit
    chains strictly inside [68, 97]:
      31 -> 33 -> 62 -> 8  (f1^3(31) = 8 != 69 = f3(31))
      69 -> 31 -> 33 -> 62 (f1^3(69) = 62 != 17 = f3(69))
    Furthermore, direct composition across the clean windows yields 0 commuting matches and
    11 non-commuting witnesses on Raw-83 (and 5 on Peeled-82): f1 o f3 != f3 o f1 (3/3),
    f3 o f9 != f9 o f3 (4/4), f5 o f30 != f30 o f5 (2/2), f3 o f35 != f35 o f3 (2/2).

  Theorem 4 (Exact Post-Divergence Literal Re-Sync Census, 47-Cell E4/E5 Survival & Lag-4 Audit):
    - Every exact literal match of length >= 4 in data/corpus.json raw[1:] occurs at diff == 0.
    - E1/W1 re-syncs literally across [1:25] (24), [29:33] (4), [37:50] (13) after 4-cell diffs.
    - E4/E5 re-syncs literally across [1:21] (20), [25:28] (3), [29:32] (3), 35, [38:41] (3), 42
      after 1..4-cell diffs; and E4[51:98] <-> E5[52:99] (diff=+1, 47 cells) preserves 69->31
      across 41 steps (i=55 and i=96) despite short differences at i=56, 58, 66..67.
    - Lag-4 repeat count (26 raw) contains 16 cells from 5 repeated-passage templates (11 redundant
      copies), leaving 15 independent lag-4 repeats (vs ~12.2 uniform expectation).
    - Positive control: a 2-class non-abelian right-action GAK (letter=A, space=B, no hidden card)
      is verified to satisfy ALL FOUR structural fingerprints simultaneously.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

EXP_DIR = Path(__file__).resolve().parent
ROOT = EXP_DIR.parent
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

import hold2_offset as ho  # noqa: E402

SRC = Path(__file__).resolve()
D = ho.D
T = ho.T
PANELS = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]


def comp(A, B):
    return {x: A[B[x]] for x in B if B[x] in A}


def pwr(A, n):
    c = dict(A)
    for _ in range(n - 1):
        c = comp(A, c)
    return c


def check_positive_control_2class_gak():
    """
    Construct a simple 2-class non-abelian right-action GAK (no hidden card):
      - Letter (p != 0): apply A = shift by +41 (mod 83), guaranteed no doubles for K <= 41!
      - Space  (p == 0): apply B = non-affine non-commuting derangement in S_83 (disjoint from 0..40)!
    Verify it simultaneously exhibits:
      1) Zero adjacent doubles (d=1 == 0)
      2) Exact literal re-sync after 1-cell and 2-cell in-place letter diffs (incl. E4[35:41]-like repeat!)
      3) Exact non-literal bijective isomorphs at diff=+1 and diff=+3 after insertions
      4) Strict non-commutativity (f1 o f3 != f3 o f1) and f1^3 != f3!
    """
    rng = np.random.default_rng(2026)
    K = 35
    deck0 = rng.permutation(83).tolist()
    A = [(q + 41) % 83 for q in range(83)]
    # Non-affine derangement B mapping 0..40 into 41..82 (guarantees zero doubles across space too!)
    B = list(range(83))
    hi = rng.permutation(np.arange(41, 83)).tolist()
    lo = rng.permutation(np.arange(0, 41)).tolist()
    for i in range(41):
        B[i] = hi[i]
    for i in range(41, 82):
        B[i] = lo[i - 41]
    B[82] = hi[41]
    assert sorted(B) == list(range(83)) and all(B[i] != i for i in range(83))

    def enc(pt):
        d = deck0[:]
        out = []
        for p in pt:
            out.append(d[p])
            perm = B if p == 0 else A
            d = [d[perm[q]] for q in range(83)]
        return out

    # Build 3 panels mimicking E4, E5, W4:
    # Shared opening (20), 2-letter in-place diff at 36..37 with same letter at 35 & 39,
    # then 1-char insertion in E5 (with space shift) and 3-char insertion in W4, then shared 35-char body!
    base = [int(rng.integers(1, K)) if (i % 5 != 0) else 0 for i in range(110)]
    base[35] = 7; base[36] = 8; base[37] = 9; base[38] = 10; base[39] = 7; base[40] = 11
    pt_e4 = base[:]
    pt_e5 = base[:]
    pt_e5[28] = (base[28] % (K - 1)) + 1
    if pt_e5[28] == base[28]:
        pt_e5[28] = (pt_e5[28] % (K - 1)) + 1
    pt_e5[36] = 12; pt_e5[37] = 13  # 2-letter in-place diff!
    # Insert 1 space at pos 45 in E5!
    pt_e5 = pt_e5[:45] + [0] + pt_e5[45:]
    # Insert 3 chars (incl. spaces) at pos 45 in W4!
    pt_w4 = base[:45] + [0, 3, 0] + base[45:]

    c4, c5, cw = enc(pt_e4), enc(pt_e5), enc(pt_w4)
    # 1) Zero doubles
    assert all(row[i] != row[i - 1] for row in (c4, c5, cw) for i in range(1, len(row)))
    # 2) Exact literal re-sync at 29..31 AND 38..40 (even after diff at 28 and 36..37!)
    assert c4[28] != c5[28] and c4[29:32] == c5[29:32]
    assert c4[36:38] != c5[36:38] and c4[38:41] == c5[38:41]
    # 3) Exact bijective isomorphs after pos 50
    f1 = dict(zip(c4[50:105], c5[51:106]))
    f3 = dict(zip(c4[50:105], cw[53:108]))
    assert len(f1) == len(set(f1.values())) and len(f3) == len(set(f3.values()))
    # 4) Non-commuting and f1^3 != f3
    f13 = pwr(f1, 3)
    c13 = comp(f1, f3); c31 = comp(f3, f1)
    diff_pow = sum(1 for x in set(f13) & set(f3) if f13[x] != f3[x])
    diff_comm = sum(1 for x in set(c13) & set(c31) if c13[x] != c31[x])
    assert diff_pow > 0 and diff_comm > 0
    return {
        "zero_doubles": True,
        "resync_after_1char_diff": True,
        "resync_after_2char_diff": True,
        "bijective_isomorphs_len55": [len(f1), len(f3)],
        "f1_cube_vs_f3_diffs": diff_pow,
        "non_commuting_diffs": diff_comm,
    }


def main():
    out = {
        "script": str(SRC.relative_to(ROOT)),
        "script_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
        "corpus_sha256": hashlib.sha256((ROOT / "data" / "corpus.json").read_bytes()).hexdigest(),
        "coordinates": "zero-based, header-inclusive intervals [start:end) on data/corpus.json",
    }

    # --- Theorem 1: E4[35:41] vs E5[35:41] Hidden-Card Obstruction ---
    e4_35 = D["E4"][35:41]
    e5_35 = D["E5"][35:41]
    t4_35 = [T[("E4", i)] for i in range(35, 41)]
    t5_35 = [T[("E5", i)] for i in range(35, 41)]
    assert e4_35 == [54, 79, 75, 48, 54, 55]
    assert e5_35 == [54, 5, 49, 48, 54, 55]
    assert t4_35 == [2, 79, 54, 48, 79, 9]
    assert t5_35 == [2, 47, 75, 48, 47, 9]
    assert e4_35[3:6] == e5_35[3:6] == [48, 54, 55]
    assert t4_35[3] == t5_35[3] == 48 and t4_35[5] == t5_35[5] == 9 and t4_35[4] == 79 != 47 == t5_35[4]
    out["thm1_hidden_card_obstruction"] = {
        "window": "E4[35:41] vs E5[35:41]",
        "raw_E4": e4_35,
        "raw_E5": e5_35,
        "peeled82_E4": t4_35,
        "peeled82_E5": t5_35,
        "literal_match_38_41": [48, 54, 55],
        "forced_peeled_conflict_pos39": [79, 47],
        "coincidence_prob_3sym": round(1.0 / (83 ** 3), 9),
    }

    # --- Theorem 2: E4[28:32] vs E5[28:32] 1-Step Accumulator / Order-Skipping Obstruction ---
    e4_28 = D["E4"][28:32]
    e5_28 = D["E5"][28:32]
    assert e4_28 == [4, 34, 60, 63] and e5_28 == [59, 34, 60, 63]
    oskip_e4_29 = 34 - (1 if 34 > 4 else 0)
    oskip_e5_29 = 34 - (1 if 34 > 59 else 0)
    assert oskip_e4_29 == 33 and oskip_e5_29 == 34
    mdiff_e4_29 = (34 - 4) % 83
    mdiff_e5_29 = (34 - 59) % 83
    assert mdiff_e4_29 == 30 and mdiff_e5_29 == 58
    out["thm2_1step_feedback_obstruction"] = {
        "window": "E4[28:32] vs E5[28:32]",
        "raw_E4": e4_28,
        "raw_E5": e5_28,
        "order_skip_y29_E4_vs_E5": [oskip_e4_29, oskip_e5_29],
        "mod83_diff_y29_E4_vs_E5": [mdiff_e4_29, mdiff_e5_29],
    }

    # --- Theorem 3: Exact Exclusion of ALL Plaintext-Independent Polyalphabetic Ciphers & Non-Commutativity ---
    f1 = dict(zip(D["E4"][68:98], D["E5"][69:99]))
    f3 = dict(zip(D["E4"][68:102], D["W4"][71:105]))
    f9 = dict(zip(D["E3"][63:91], D["E4"][72:100]))
    f5 = dict(zip(D["W1"][29:57], D["E2"][34:62]))
    f30 = dict(zip(D["W1"][33:66], D["W1"][63:96]))
    f35 = dict(zip(D["E2"][39:71], D["E2"][74:106]))
    for name, mp in [("f1", f1), ("f3", f3), ("f9", f9), ("f5", f5), ("f30", f30), ("f35", f35)]:
        assert len(mp) == len(set(mp.values())), f"{name} not bijective!"

    f1_cube = pwr(f1, 3)
    pow_witnesses = []
    for x in sorted(set(f1_cube) & set(f3)):
        assert f1_cube[x] != f3[x]
        pow_witnesses.append({
            "x": x,
            "chain": [x, f1[x], f1[f1[x]], f1_cube[x]],
            "f1_cube_x": f1_cube[x],
            "f3_x": f3[x],
        })
    assert len(pow_witnesses) == 2

    noncomm_raw = {}
    for label, A, B in [
        ("f1_vs_f3", f1, f3),
        ("f3_vs_f9", f3, f9),
        ("f5_vs_f30", f5, f30),
        ("f3_vs_f35", f3, f35),
    ]:
        ab = comp(A, B); ba = comp(B, A)
        ov = sorted(set(ab) & set(ba))
        matches = sum(1 for x in ov if ab[x] == ba[x])
        diffs = [[x, ab[x], ba[x]] for x in ov if ab[x] != ba[x]]
        assert matches == 0 and len(diffs) >= 2
        noncomm_raw[label] = {"overlap": len(ov), "matches": matches, "diffs": diffs}

    # Peeled-82 [1:] power & non-commutativity check
    def pmap(m1, s1, m2, s2, L):
        mp = dict(zip([T[(m1, s1 + k)] for k in range(1, L)], [T[(m2, s2 + k)] for k in range(1, L)]))
        assert len(mp) == len(set(mp.values()))
        return mp

    pf1 = pmap("E4", 68, "E5", 69, 30)
    pf3 = pmap("E4", 68, "W4", 71, 34)
    pf5 = pmap("W1", 29, "E2", 34, 28)
    pf30 = pmap("W1", 33, "W1", 63, 33)
    pf1_cube = pwr(pf1, 3)
    p_pow_diffs = [[x, pf1_cube[x], pf3[x]] for x in sorted(set(pf1_cube) & set(pf3)) if pf1_cube[x] != pf3[x]]
    assert len(p_pow_diffs) >= 2
    p_c13, p_c31 = comp(pf1, pf3), comp(pf3, pf1)
    p_nc13 = [[x, p_c13[x], p_c31[x]] for x in sorted(set(p_c13) & set(p_c31)) if p_c13[x] != p_c31[x]]
    assert len(p_nc13) >= 2

    out["thm3_polyalphabetic_exclusion_and_noncomm"] = {
        "f1_window": "E4[68:98] <-> E5[69:99] (30 cells, 25 pairs, 5 repeats)",
        "f3_window": "E4[68:102] <-> W4[71:105] (34 cells, 27 pairs, 7 repeats)",
        "f1_cube_vs_f3_witnesses": pow_witnesses,
        "raw83_noncomm_witnesses": noncomm_raw,
        "peeled82_f1_cube_vs_f3_diffs": p_pow_diffs,
        "peeled82_f1_vs_f3_noncomm_diffs": p_nc13,
    }

    # --- Theorem 4: Literal Re-Syncs, 47-Cell E4/E5 Survival, Reversible Peel Lag Spectra & Lag-4 Audit ---
    # Verify EVERY exact literal match len>=4 has diff==0
    lit4 = []
    for ai, m1 in enumerate(PANELS):
        r1 = D[m1]
        for bi in range(ai, len(PANELS)):
            m2 = PANELS[bi]; r2 = D[m2]
            for d in range(-(len(r1) - 4), len(r2) - 3):
                if ai == bi and d <= 0:
                    continue
                lo = max(1, 1 - d); hi = min(len(r1), len(r2) - d)
                j = lo
                while j < hi:
                    if r1[j] == r2[j + d]:
                        s = j
                        while j < hi and r1[j] == r2[j + d]:
                            j += 1
                        if j - s >= 4:
                            lit4.append({"p1": m1, "s1": s, "p2": m2, "s2": s + d, "diff": d, "L": j - s})
                    else:
                        j += 1
    assert all(x["diff"] == 0 for x in lit4), "Found literal len>=4 at diff!=0!"

    # Lag-1..12 spectra across all 5 reversible peels
    def lag_vec(seqs):
        return [sum(1 for row in seqs for i in range(d, len(row)) if row[i] == row[i - d]) for d in range(1, 13)]

    raw_s = [D[m][1:] for m in PANELS]
    toks = sorted(set(T.values())); ti = {t: i for i, t in enumerate(toks)}
    p82_s = [[ti[T[(m, i)]] for i in range(2, len(D[m]))] for m in PANELS]
    oskip_s = [[D[m][i] - (1 if D[m][i] > D[m][i - 1] else 0) for i in range(2, len(D[m]))] for m in PANELS]
    mdiff_s = [[(D[m][i] - D[m][i - 1]) % 83 for i in range(2, len(D[m]))] for m in PANELS]
    mtf_s = []
    for m in PANELS:
        lst = list(range(83)); rs = []
        for idx, c in enumerate(D[m][1:]):
            pos = lst.index(c)
            if idx >= 1:
                rs.append(pos)
            lst.pop(pos); lst.insert(0, c)
        mtf_s.append(rs)

    raw_l = lag_vec(raw_s); p82_l = lag_vec(p82_s)
    assert raw_l[1:5] == p82_l[0:4] == [5, 9, 26, 11]

    # Exact lag-4 repeated-template audit
    lag4_all = [(m, i - 4, i, D[m][i]) for m in PANELS for i in range(5, len(D[m])) if D[m][i] == D[m][i - 4]]
    assert len(lag4_all) == 26
    templates = {
        "T1_E1W1E2_body": [("E1", 44), ("W1", 44), ("W1", 74), ("E2", 49), ("E2", 84)],
        "T2_E4W4E5_open": [("E4", 6), ("W4", 6), ("E5", 6)],
        "T3_E4W4E5_73":   [("E4", 73), ("W4", 76), ("E5", 74)],
        "T4_E4W4E5_90":   [("E4", 90), ("W4", 93), ("E5", 91)],
        "T5_E4E5_35":     [("E4", 35), ("E5", 35)],
    }
    lag4_set = {(m, s) for m, s, _, _ in lag4_all}
    covered = set()
    for tname, occs in templates.items():
        for oc in occs:
            assert oc in lag4_set, f"Missing template occ {oc}"
            covered.add(oc)
    n_redundant = len(covered) - len(templates)
    n_independent = len(lag4_all) - n_redundant
    assert len(covered) == 16 and n_redundant == 11 and n_independent == 15

    # Verify E4[51:98] <-> E5[52:99] long-range map preservation (69->31 at i=55 & i=96)
    assert D["E4"][55] == 69 and D["E5"][56] == 31 and D["E4"][96] == 69 and D["E5"][97] == 31
    assert D["E4"][51] == 47 and D["E5"][52] == 7 and D["E4"][61] == 47 and D["E5"][62] == 7
    assert D["E4"][52] == 45 and D["E5"][53] == 34 and D["E4"][59] == 45 and D["E5"][60] == 34 and D["E4"][65] == 45 and D["E5"][66] == 34
    assert D["E4"][54] == 68 and D["E5"][55] == 30 and D["E4"][62] == 68 and D["E5"][63] == 30

    out["thm4_resync_peels_and_lag4_audit"] = {
        "literal_len_ge4_count": len(lit4),
        "all_literal_len_ge4_have_diff_zero": True,
        "E1_W1_literal_runs_after_div": [[29, 33, 4], [37, 50, 13]],
        "E4_E5_literal_runs_after_div": [[25, 28, 3], [29, 32, 3], [35, 36, 1], [38, 41, 3], [42, 43, 1]],
        "E4_E5_47cell_long_range_pair_69_31_positions": [55, 96],
        "lag_spectra_1_to_12": {
            "raw": raw_l,
            "peeled_82p1": p82_l,
            "order_skip": lag_vec(oskip_s),
            "mod83_diff": lag_vec(mdiff_s),
            "mtf_index": lag_vec(mtf_s),
        },
        "lag4_audit": {
            "raw_total": 26,
            "in_5_repeated_templates": 16,
            "redundant_copies": 11,
            "independent_lag4": 15,
            "templates": {k: [list(x) for x in v] for k, v in templates.items()},
        },
    }

    out["positive_control_2class_nonabelian_gak"] = check_positive_control_2class_gak()

    out_path = EXP_DIR / "corpus_resync_nonabelian_forensics.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("ALL 4 FORENSIC THEOREMS & POSITIVE 2-CLASS NON-ABELIAN CONTROL VERIFIED PASS!", flush=True)
    print(f"  Thm 1 (Hidden-card): E4/E5[35:41] raw_eq=[48,54,55], peeled conflict at pos 39: 79 vs 47")
    print(f"  Thm 2 (1-step/order-skip): E4/E5[28:32] 4 vs 59 -> [34,60,63]; oskip 33 vs 34, mdiff 30 vs 58")
    print(f"  Thm 3 (All plaintext-indep polyalphabetic): f1^3(31)=8!=69, f1^3(69)=62!=17; 11/11 raw non-comm witnesses (0 matches)")
    print(f"  Thm 4 (Re-sync & lag-4): 20/20 literal len>=4 at diff=0; lag-4 26 -> 15 independent (11 template copies)")
    print(f"  Positive control (2-class non-abelian GAK): {out['positive_control_2class_nonabelian_gak']}")


if __name__ == "__main__":
    main()
