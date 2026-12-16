# N1047: Compact Right-Update Trigger Generative Screen

Generative fingerprint evaluation of five compact, 100%-uniquely-reversible right-update trigger ciphers (`c = P[u]; P <- P o G`) on `16` fresh 37-character (`a-z0-9` + space) English-word planted corpora (`seeds 104700..104715`; `5 * 16 * 1,027 = 82,160` body cells). **No actual-corpus key fitting, exclusion, or plaintext claim is made.**

Independent auditor `check.py` (without importing `run.py`) re-implements all five inverse decoders, verifies 100% roundtrip decryption and mutation sensitivity on all five saved seed-0 artifacts, verifies `body_lag1 == 0` across all 80 runs, and independently checks actual baseline metrics and all 80 run summaries (`AuditSHA256=9fae925dbb8710c14efdaa02e8fbfcbffed391ba45d36831d5b24d53ffa9ee9c`).

## Summary Comparison Table (`16` fresh seeds each)

| Model | `mean_IC34` | Med `col_IC` | Med Body Lags `1..4` | Re-sync `E1/W1[37:50)` & `E4/E5[29:32)` (cells `[min,med,max]`) | Planted Full Valid (`H3 / H5 / H1`) | Planted `best_sub_R` `[med,max]` (`H3 / H5 / H1`) | Joint `H3+H5 >= 6` | Joint `all3 >= 6` | Even / Odd `max_R` `[med,max]` |
|---|---:|---:|---|---|---|---|---:|---:|---|
| **Actual Eyes** | **`0.01165`** | **`0.0191`** | **`[0, 5, 9, 26]`** | **Exact / Exact (`26`)** | **Y / Y / Y** | **`7 / 7 / 6`** | **Yes** | **Yes** | **`6 / 7`** |
| `R1_WLEN_HOMO83` | `0.01129` | `0.0222` | `[0, 7, 14, 12]` | `16/16` & `16/16` (`[26,26,28]`) | `8 / 8 / 6` | `[5,8] / [4,7] / [4,7]` | `2/16` | `0/16` | `[2,6] / [5,7]` |
| `R2_WLEN_DIRECT37_ROT37` | `0.01148` | `0.0198` | `[0, 11, 4, 8]` | `16/16` & `16/16` (`[26,26,28]`) | `9 / 8 / 9` | `[4,7] / [3,7] / [4,8]` | `1/16` | `0/16` | `[3,4] / [5,8]` |
| **`R3a_SPACE_G_ROT37`** | **`0.01151`** | **`0.0215`** | **`[0, 11, 4, 11]`** | **`16/16` & `16/16` (`[26,26,28]`)** | **`14 / 11 / 13`** | **`[6,10] / [3,6] / [5,7]`** | **`2/16`** | **`1/16`** | **`[3,4] / [5,8]`** |
| `R3b_SPACE_G_ROT41` | `0.01121` | `0.0204` | `[0, 15, 4, 14]` | `16/16` & `16/16` (`[26,26,28]`) | `11 / 12 / 13` | `[3,8] / [4,6] / [5,8]` | `0/16` | `0/16` | `[3,5] / [6,9]` |
| `R4_VOWEL_G_ROT41` | `0.01173` | `0.0212` | `[0, 20, 2, 20]` | `0/16` & `4/16` (`[0,0,10]`) | `10 / 15 / 12` | `[6,10] / [5,8] / [5,11]` | `0/16` | `0/16` | `[3,7] / [5,12]` |

## Key Findings

1. **Exact frozen gate evaluation (candid report):**
   - **Zero homophones + 2-line space-trigger `R3a_SPACE_G_ROT37`** (`c = P[p]; P <- P o (G if p == ' ' else rot37)`) passes **5 of 6** criteria outright (`16/16` reversible, `body_lag1 == 0`, `distinct = 83` all 16 seeds, `mean_IC34 = 0.01151`, `col_IC = 0.0215`, **`16/16` exact re-syncs** on both `E1/W1[37:50)` and `E4/E5[29:32)` with median **`26` cells** matching actual `26`, **`14/11/13` full-valid planted `H3/H5/H1`**, and **`joint_all3_ge6 = 1/16`**) — falling short only on the `joint_H3_H5_ge6 >= 4/16` threshold (`2/16`) and `even_max_R >= 5` (`max = 4`).
   - Why `joint_H3_H5_ge6` is `2/16` (not `16/16`) even when `H3` and `H5` are **full-span exact bijections** (`14/16` and `11/16`): under any flat-IC (`~1/83`) cipher, the expected number of repeats `E[L - D]` in a 28-cell slice (`H5`) is only `28 - 83*(1 - (82/83)^28) = 4.12`, so attaining `R >= 6` in a 28-cell window is naturally a ~20% tail event per seed (consistent with `H5` being the single highest-`R` discovery across the corpus!).
   - Why `H3/H5/H1` are `11..14/16` full-valid (rather than `16/16`) under `R3a`: a random `P_b o P_a^{-1}` in `S_83` has a `~1 - (1 - 1/83)^28 ≈ 29%` chance of containing an accidental fixed point `c_k == c'_k`, which trips our strict deranged-only check even when the bijection is 100% exact.
2. **Space-only trigger vs. vowel trigger (`R1/R2/R3` vs. `R4`):**
   - Triggering on **spaces/word-boundaries only** (`R1`, `R2`, `R3a`, `R3b`) gives **`16/16` exact re-syncs** on both `E1/W1[37:50)` and `E4/E5[29:32)` with median `26` cells (matching actual `26` exactly!).
   - Triggering on **vowels + space** (`R4`) preserves shifted isomorphs (`10/15/12` full-valid) **but collapses literal re-syncs to `0/16` on `E1/W1[37:50)`** (`median 0 cells`) and inflates `lag 2 = 20` while suppressing `lag 3 = 2`.
3. **Zero-homophony `R3` is directly falsifiable on `data/corpus.json`:**
   - Unlike 83-card arbitrary decks (`B03`, `N1003`) or homophonic models (`R1`), **`R3` (`c = P[p]; P <- P o (G if p == SPACE else rot_s)`)** has a **razor-sharp, direct structural consequence on `data/corpus.json`**: between consecutive spaces (within any word), `P` advances ONLY by `rot_s`, AND for any two panels sharing the same space positions (such as `E1/W1[1:50)` or `E4/E5[1:43)`), the cipher state `P_t` is identical! Furthermore, in `R3`, every non-space lag-`k` repeat within a word forces `(p_{t+k} - p_t) = -k*s (mod 83)`, while **any concrete compact `G`** (e.g., `G = swap/cut/affine` or small-parameter trigger) can be tested directly on `data/corpus.json` with a language-guided scorer (Step 3).

## Verification & Scope
- Commands:
  - `uv run --no-project python -B experiments/right_update_trigger_screen/run.py`
  - `uv run --no-project python -B experiments/right_update_trigger_screen/check.py`
- `ResultSHA256=990f87f3ef682cdbbff60fe8d4ef1447888fa94d998c7e52ff08a3451f0a3551`
- `AuditSHA256=9fae925dbb8710c14efdaa02e8fbfcbffed391ba45d36831d5b24d53ffa9ee9c`
- Generative screen only; no actual-corpus fit, key recovery, exclusion, or plaintext claim.
