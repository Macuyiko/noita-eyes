# N1046: Generative Fingerprint Screen of Eight Compact Non-Deck Ciphers on 0..82

Purely generative discrimination screen on `16` shared synthetic 37-character (`a-z0-9` + space) English-word planted corpora (`seeds 104600..104615`) matching `data/corpus.json`'s panel lengths, nested literal opening prefixes, distinct-word re-sync envelopes (`E1/W1[25:29), [33:37)` and `E4/E5[21:25), 28, [32:35), [36:38)`), and planted repeated plaintext passages at exact `H3`, `H5`, and `H1` coordinates. **No actual-corpus key fitting, optimization, or plaintext claim is made.**

All `8 * 16 * 1,027 = 131,456` generated body cells pass 100% unique inverse decryption (`0` errors). An independent auditor (`check.py`, without importing `run.py`) re-implements all 8 decoders from scratch, verifies 100% exact roundtrip decryption and mutation sensitivity on all 8 saved seed-0 artifacts, verifies body-only `lag1 == 0` on all 7 anti-double models, and independently checks the actual baseline profile and all 128 run summaries (`AuditSHA256=990e7817193c4b8cd8513075961471dfb463e8422268da5fba4d8625f25f453f`).

## Summary Comparison Table (`16` seeds each)

| Model | Revers. | `mean_IC34` | Med `col_IC` | Med Lags `1..4` | Re-sync `E1/W1[37:50)` & `E4/E5[29:32)` (med cells) | Planted Full Valid (`H3 / H5 / H1`) | Planted `best_sub_R` `[med, max]` (`H3 / H5 / H1`) | Joint `H3+H5 >= 6` | Even / Odd `max_R` `[med, max]` |
|---|---|---:|---:|---|---|---|---|---:|---|
| **Actual `data/corpus.json`** | — | **`0.01166`** | **`0.0191`** | **`[0, 5, 9, 26]`** | **Exact / Exact (`26`)** | **Y / Y / Y** | **`7 / 7 / 6`** | **Yes** | **`6 / 7`** |
| `M1a_ENIGMA_NO_FB` | `16/16` | `0.01233` | `0.0196` | `[12, 11, 11, 10]` | `16/16` & `16/16` (`48`) | `0 / 0 / 0` | `[0,1] / [0,0] / [0,0]` | `0/16` | `[2,2] / [2,2]` |
| `M1b_ENIGMA_SKIP` | `16/16` | `0.01157` | `0.0208` | `[0, 12, 12, 12]` | `13/16` & `16/16` (`48`) | `0 / 0 / 0` | `[0,0] / [0,0] / [0,1]` | `0/16` | `[2,2] / [2,2]` |
| `M2_RC4_MOD83` | `16/16` | `0.01142` | `0.0212` | `[0, 13, 10, 12]` | `16/16` & `16/16` (`48`) | `0 / 0 / 0` | `[0,0] / [0,0] / [0,1]` | `0/16` | `[2,2] / [2,2]` |
| **`M3a_TRIG_RIGHT_WPOS`** | **`16/16`** | **`0.01125`** | **`0.0200`** | **`[0, 7, 14, 15]`** | **`9/16` & `10/16` (`17`, max `26`)** | **`7 / 8 / 5`** | **`[6,11] / [3,7] / [4,8]`** | **`0/16`** | **`[3,5] / [4,8]`** |
| `M3b_TRIG_RIGHT_RR` | `16/16` | `0.01061` | `0.0207` | `[0, 6, 7, 9]` | `0/16` & `5/16` (`4`) | `0 / 0 / 0` | `[0,2] / [0,2] / [0,1]` | `0/16` | `[2,2] / [2,2]` |
| `M4a_FINITE_MEM_SBOX` | `16/16` | `0.01372` | `0.0373` | `[0, 14, 13, 14]` | `0/16` & `0/16` (`16`) | `0 / 0 / 0` | `[0,0] / [0,0] / [0,0]` | `0/16` | `[2,3] / [2,3]` |
| `M5_FEISTEL_PAIR` | `16/16` | `0.01136` | `0.0194` | `[0, 11, 11, 13]` | `2/16` & `1/16` (`25`) | `0 / 0 / 0` | `[0,0] / [0,1] / [0,0]` | `0/16` | `[2,2] / [2,3]` |
| `M6_POS_NONABELIAN_STEP` | `16/16` | `0.01385` | `0.0208` | `[0, 7, 22, 14]` | `16/16` & `15/16` (`36`) | `0 / 0 / 0` | `[0,1] / [0,1] / [1,2]` | `0/16` | `[2,3] / [2,3]` |

*(Note on `lag1_max = 1` in `result.json` for `M1b..M6`: all 7 anti-double models have strictly `0` adjacent repeats inside the body `[1:]` — verified in `audit.json` — and occasional `lag1 = 1` counts in `result.json` occur exclusively at the fixed external header-to-body join `raw[0] == raw[1]`.)*

## Key Diagnostic Conclusions

1. **Frozen joint-anchor gate (`joint_H3_H5_ge6 >= 2/16` or `joint_all3_ge6 >= 1/16`):** **NONE** of the eight exact recipes passes (`0/16` across all 8 models). This failure is reported candidly without retuning.
2. **Stark 7-vs-1 structural separation:**
   - **All 5 position-driven / stationary-window / pair-block models (`M1a`, `M1b`, `M2`, `M4a`, `M5`, `M6`) plus stateful round-robin homophony (`M3b`)** produce **`0/16` full-valid anchors** on `H3`, `H5`, and `H1`, with `best_sub_R <= 2` across every single seed (`336/336` anchor checks).
     - Position-driven ciphers (`M1a/M1b` Enigma, `M2` RC4-mod-83, `M6` LFSR-stepped right-update) effortlessly produce exact literal re-syncs (`13..16/16`), flat `IC34`, and zero periodic `col_IC`, **but structurally destroy shifted isomorphs** because the cipher applies different transitions at `t` vs. `t + delta`.
     - Stationary `m=2` plaintext-window S-box (`M4a`) fails both `col_IC` (`0.0373`, periodic/static leak) and deranged isomorphs (repeated phrases become literal copies rather than non-literal bijections).
     - Stateful per-letter round-robin homophony (`M3b`) fails both re-syncs (`0/16` on `E1/W1[37:50)`) and shifted isomorphs (`0/16`) due to per-letter homophone phase drift.
   - **ONLY `M3a_TRIG_RIGHT_WPOS` (plaintext-triggered non-commuting RIGHT-update `P <- P o G` + local-context `w_pos` homophones)** simultaneously hits every major structural feature individually:
     - Flat `mean_IC34 = 0.01125` (actual `0.01166`), zero periodic `col_IC = 0.0200` (actual `0.0191`), low `lag 2 = 7` (actual `5`),
     - Exact post-divergence literal re-syncs on both `E1/W1[37:50)` (`9/16`) and `E4/E5[29:32)` (`10/16`), with total re-sync cells up to `26` (actual `26`),
     - Full-span deranged bijections at the exact planted coordinates of `H3` (`7/16`, max `R=11`), `H5` (`8/16`, max `R=7`), and `H1` (`5/16`, max `R=8`), including seed `104614` where all three anchors are simultaneously full-valid (`R = 6, 3, 3`).
3. **Why `M3a` missed `joint_H3_H5_ge6` (`0/16`):** Two concrete, identifiable causes visible directly in the 16 runs (retained as a diagnostic for future design, not a rescue):
   - **Cause 1 (Trigger parity at window entry & burst end):** `G_{prev_p % 2}` depends on the character immediately *before* each space, so `H5` (starting with `' '`) desyncs on entry in half the seeds, and `E1/W1` bursts desync whenever the differing 4-letter words end in opposite-parity letters (`9/16` instead of `16/16`). A trigger based on **word-length parity** (or within-word property independent of the preceding word) eliminates entry/burst desync without sacrificing non-commutation.
   - **Cause 2 (Homophone spread dilutes `R` inside 28-cell phrases):** Spreading 37 characters across 83 `w_pos`-indexed pools lowers expected repeat count `R` inside a 28-cell slice (`H5` median `R = 3` even when `full_valid = True`, vs. actual `R = 7`). Reducing within-word homophone spread (or moving flat-IC mixing into a compact per-character right-update rather than 83-way homophone splitting) directly addresses this gap.

## Verification & Scope
- Commands:
  - `uv run --no-project python -B experiments/nondeck_generative_screen/run.py`
  - `uv run --no-project python -B experiments/nondeck_generative_screen/check.py`
- `ResultSHA256=43ceb86fd0c9355df57b686c2fb6c43b3a061b404c0645d479bc995fa6dcc567`
- `AuditSHA256=990e7817193c4b8cd8513075961471dfb463e8422268da5fba4d8625f25f453f`
- Generative fingerprint screen only; no actual-corpus exclusion, key recovery, language identification, or plaintext claim.
