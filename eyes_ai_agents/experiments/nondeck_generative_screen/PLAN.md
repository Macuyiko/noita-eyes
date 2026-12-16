# N1046 Plan: Generative Fingerprint Screen of Compact Non-Deck Authorable Ciphers on 0..82

## Context and Motivation
Following `docs/WORKING_DIRECTION.md`, `docs/PREMISE_EVIDENCE_MAP.md`, and `N1045` (which falsified fixed 4-cell block alignment, triangle-orientation parity, and direct base-5 digit edits), we screen **eight compact, developer-authorable, non-deck cipher variants** operating natively on `0..82` with a 37-character plaintext alphabet (`a-z0-9` + space) before investing in any key-recovery solver.

No target ciphertext fitting, key recovery, or plaintext claim is made here. This is a strictly **generative discrimination screen**: a candidate family is only worth advancing to key recovery if it can simultaneously reproduce the joint structural fingerprint of `data/corpus.json` while remaining **100% uniquely reversible** on every generated cell (per `N783`).

## Target Structural Fingerprint (`data/corpus.json`, body `1,027` cells, external `raw[0]`)
1. **100% Unique Reversibility (Hard Gate):** Exact inverse decryption recovers every single body character across all `16 * 1,027 = 16,432` cells per model (`0` decryption errors).
2. **Alphabet & Short-Lag Profile:**
   - Actual: `distinct = 83`, `lag 1 = 0`, `lag 2 = 5`, `lag 3 = 9`, `lag 4 = 26`.
   - Pass band: `lag 1 == 0`, `distinct >= 80`, median `lag 2 <= 15`, median `lag 3 <= 18`.
3. **Flat Local 34-Cell Sliding IC (`mean_IC34`):**
   - Actual: `0.011658`.
   - Pass band: `[0.0080, 0.0160]`.
4. **No Periodic Column-IC Spike (`max_per_panel_col_IC`, `d = 2..60`, body):**
   - Actual: `0.019064` (`N779`; control max `0.026562`).
   - Pass band: median `<= 0.0300`.
5. **Post-Divergence Literal Re-Syncs Under Distinct-Word Edits:**
   - Using shared realistic 37-char English-word templates with exact corpus panel lengths, exact nested opening prefixes, distinct 4-char edits at `E1/W1[25:29)` & `[33:37)` (identical `[29:33)` & `[37:50)`), and distinct edits at `E4/E5[21:25)`, `28`, `[32:35)`, `[36:38)` (identical `[25:28)`, `[29:32)`, `35`, `[38:41)`).
   - Measure exact 13/13 match rate on `E1/W1[37:50)`, exact 3/3 match rate on `E4/E5[29:32)` (immediately after the 1-cell edit at `pos 28`), and total post-divergence re-sync cells (`min_run = 3`; actual = `26`).
6. **Planted Shifted Non-Literal Isomorphs (`H3`, `H5`, `H1`) — Exact Planted-Anchor Check (per `N783`):**
   - Plant identical 37-char plaintext passages at the exact observed coordinates `H3 = E4[68:102)==W4[71:105)` (L=34), `H5 = W1[29:57)==E2[34:62)` (L=28), and `H1 = E2[39:71)==E2[74:106)` (L=32), preserving their mutual 23-cell overlap `W1[34:57)==E2[39:62)==E2[74:97)`.
   - Measure: (a) exact deranged bijection `R` specifically at the planted `H3`, `H5`, `H1` windows (recording valid full-span count and best valid deranged sub-window `R` inside each planted coordinate diagonal!), and (b) corpus-wide even-shift and odd-shift `max_R` (excluding `E4/W4 d=3`).
   - Pass criterion for joint anchor signal: at least `>= 1/16` seeds simultaneously achieve planted-diagonal deranged `R >= 6` on ALL THREE planted anchors `H3`, `H5`, `H1` (or `>= 2/16` on `H3` and `H5` jointly).

## Eight Compact Non-Deck Variants Screened (16 seeds `104600..104615` each)
All models use a fixed frequency-balanced 83-symbol homophone partition over 37 characters (`a-z0-9` + space) where every character has `len(pool) >= 2` (total 83; top-9 frequent characters receive 3–4 homophones, remaining 28 receive 2), guaranteeing `owner[u]` is uniquely invertible:

1. **`M1a_ENIGMA_NO_FB`:** Two-rotor Enigma-style `E_t(x) = R1_t^-1(R2_t^-1(Ref(R2_t(R1_t(x)))))` on `0..82` (`r1 = t % 83`, `r2 = (t // 19) % 83`, involution `Ref` with 41 transpositions + 1 fixed point), `u_t = pool[p][t % len]`, no anti-double feedback.
2. **`M1b_ENIGMA_SKIP`:** Same 2-rotor Enigma with deterministic +1 homophone bump iff `E_t(u_t) == prev_c`.
3. **`M2_RC4_MOD83`:** 10-line RC4 (`KSA` + `PRGA`) generalized to modulus `83`, `c_t = (k_t + u_t) mod 83` with deterministic +1 homophone bump iff `c_t == prev_c`.
4. **`M3a_TRIG_RIGHT_WPOS`:** Space-triggered non-commuting **right-update** permutation `P_{t+1} = P_t o G_{prev_p % 2}` (triggered only when `p_t == ' '`, two fixed non-commuting 83-permutations `G_0, G_1`), `c_t = P_t(u_t)` with `selector = w_pos` (index inside current word) + anti-double bump.
5. **`M3b_TRIG_RIGHT_RR`:** Same space-triggered right-update `P_t`, but stateful per-letter round-robin homophone selector + anti-double bump.
6. **`M4a_FINITE_MEM_SBOX`:** Self-synchronizing `m=2` plaintext-window S-box `c_t = S[(u_t + 37*p_{t-2} + p_{t-1}) mod 83]` with `w_pos` selector + anti-double bump.
7. **`M5_FEISTEL_PAIR`:** 2-symbol balanced 3-round Feistel block cipher on `(u_{2k}, u_{2k+1}) in (0..82)^2` with fixed nonlinear S-box `F` and block-index tweak `k`, selecting the first of the `>= 4` homophone pairs avoiding `c0 == prev_c` and `c0 == c1`.
8. **`M6_POS_NONABELIAN_STEP`:** Position-driven aperiodic non-commuting right-update `P_{t+1} = P_t o G_{bit(t)}` (where `bit(t)` is a fixed LFSR-driven schedule stepping on ~1/5 of positions, independent of plaintext), `c_t = P_t(u_t)` with `w_pos` selector + anti-double bump.

## Calibration & Independent Verification
- Verify exact target baseline measurements on `data/corpus.json` (`IC34`, `lag 1..4`, `max_col_IC`, `resync_cells`, `H3/H5/H1` planted `R`, even/odd `max_R`).
- Verify 100% roundtrip inverse decryption on all `8 * 16 * 1,027 = 131,456` generated body cells.
- Independent auditor `check.py` (without importing `run.py`) independently re-implements all 8 decoders/encryptors, verifies 100% roundtrip decryption on saved sample keys/corpora, and independently recomputes all summary metrics and hashes.

## Stop Rules
- Runtime budget: `< 60` seconds total. No parameter/seed retuning after viewing outcomes.
- Any family failing unique reversibility or missing multiple core metrics (e.g., failing planted `H3/H5` isomorphs, failing literal re-syncs, or producing periodic IC spikes / 2x high local IC) is reported candidly as failing this generative fingerprint without post-hoc rescue.
