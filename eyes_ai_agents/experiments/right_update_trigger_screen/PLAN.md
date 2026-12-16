# N1047 Plan: Compact Right-Update Trigger Generative Screen (Word-Length & Zero-Homophony Variants)

## Context and Motivation
`N1046` screened eight compact non-deck mechanisms on `0..82` and found a stark 7-vs-1 structural separation: seven position-driven, stationary-memory, pair-block, and stateful-round-robin models produced `0/16` full-valid planted `H3/H5/H1` anchors (`best_sub_R <= 2`), whereas only `M3a_TRIG_RIGHT_WPOS` (space-triggered non-commuting right-update `P <- P o G` + local-context `w_pos` homophones) simultaneously produced flat `IC34`, zero periodic `col_IC`, exact post-divergence literal re-syncs, and full-span planted `H3/H5/H1` bijections — yet still failed the frozen `joint_H3_H5_ge6` gate (`0/16`).

`N1046` identified two concrete causes for that gap: (1) triggering on `prev_p % 2` leaked preceding-word parity into window entry and burst ends, and (2) 83-symbol homophone splitting diluted repeat counts `R` inside 28-cell phrases.

This separately frozen screen (`N1047`) tests **five compact, 100% uniquely reversible right-update trigger mechanisms** on **16 fresh synthetic 37-char English-word planted corpora** (`seeds 104700..104715`, same structural layout as `N1046`, external `raw[0]` headers, zero target fitting or key recovery):

## Five Compact Right-Update Variants Screened
1. **`R1_WLEN_HOMO83`:** Space-triggered word-length-parity right-update `P <- P o G_{wlen % 2}` (two fixed non-commuting 83-permutations) + frequency-balanced 83-homophone `w_pos` selector (`len >= 2` per char, anti-double bump). Direct clean fix of `M3a`'s entry/burst trigger leak while keeping 83-way homophony.
2. **`R2_WLEN_DIRECT37_ROT37`:** **Zero homophones** (`u = p in 0..36`). Emit `c = P[p]`; on non-space update `P <- P o rot37` (`(x + 37) % 83`, universally disjoint from `0..36`); on space (`p == 0`) update `P <- P o H_{wlen % 2}` where `H_0, H_1` are fixed non-commuting 83-permutations mapping `0..36` into `1..82` (guaranteeing `lag 1 = 0` universally with zero special cases).
3. **`R3a_SPACE_G_ROT37`:** Minimal **two-generator, zero-homophony** cipher (`u = p in 0..36`). Emit `c = P[p]`; on non-space `P <- P o rot37`; on space `P <- P o G` (one fixed non-commuting 83-permutation mapping `0..36` into `1..82`).
4. **`R3b_SPACE_G_ROT41`:** Same minimal two-generator zero-homophony cipher with midpoint stride `rot41` (`(x + 41) % 83`, disjoint from `0..40`).
5. **`R4_VOWEL_G_ROT41`:** Minimal two-generator zero-homophony cipher where `G` triggers on vowels or space (`a,e,i,o,u,' '`, mapping `0..36` into `37..82` so `lag 1 = 0` universally) and `rot41` triggers on all other characters.

## Frozen Pass Criteria (Evaluated Jointly Against `data/corpus.json`)
1. **100% Unique Reversibility:** Exact inverse decryption recovers all `16 * 1,027 = 16,432` body cells per variant (`0` errors) AND body-internal `lag 1 == 0` across all 16 seeds.
2. **Flat Local IC:** `mean_IC34` in `[0.0080, 0.0160]` (actual `0.01166`).
3. **No Periodic Column-IC Spike:** median `max_col_IC(d=2..60)` `<= 0.0300` (actual `0.0191`).
4. **Short-Lag Shape:** `distinct >= 80`, body `lag 1 == 0`, median `lag 2 <= 15`, median `lag 3 <= 18` (actual `0, 5, 9, 26`).
5. **Exact Literal Re-Syncs:** `>= 8/16` seeds hit exact `E1/W1[37:50)` (13/13) AND `>= 8/16` hit exact `E4/E5[29:32)` (3/3 after 1-cell edit at `pos 28`).
6. **Planted Shifted Isomorphs (`H3`, `H5`, `H1`):** `>= 4/16` seeds simultaneously achieve planted-diagonal deranged `R >= 6` on `H3` and `H5` (`joint_H3_H5_ge6 >= 4/16`) AND `>= 1/16` hit `R >= 6` on all three (`joint_all3_ge6 >= 1/16`), with corpus-wide even and odd `max_R >= 5`.

## Independent Verification & Stop Rules
- Independent `check.py` (without importing `run.py`) re-implements all 5 inverse decoders, verifies 100% roundtrip decryption and mutation sensitivity on all 5 saved seed-0 artifacts, verifies body `lag 1 == 0` across all 80 generated corpora, and independently verifies actual metrics and summaries.
- Runtime budget: `< 60` seconds. No parameter/seed retuning after viewing results. No actual-corpus fitting or plaintext claims here.
