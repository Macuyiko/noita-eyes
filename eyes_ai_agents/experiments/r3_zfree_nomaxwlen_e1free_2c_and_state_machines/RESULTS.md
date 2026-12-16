# `N1805` — Zero-Prose-Assumption (`ZFREE: no_adj=False`, `NO_MAXWLEN: max_wlen=0`, `E1`-Agnostic) Closure Across `NA26`, `B300`, Non-Rotation `U_0`, `M=2..4` Trigger-Toggled, Period-5, No-Space `K=26`, Finnish `K=29`, & Alphanumeric `K=37`

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6` + `W1[63:93)`), upgraded with exact bijection singleton-exclusivity pruning inside `privW`/`privE` (`_clear_singleton_arm`), cap=`1,500,000` nodes/rule (`10M` on calibrations).
- **Drops ALL THREE Linguistic & Stutter Caveats Simultaneously:**
  1. `no_adj = False` (`ZFREE`): arbitrary consecutive triggers (`0, 0, 0`) allowed — covers letter triggers (`"EE"`, `"AA"`, `"TT"`), double spaces, `". "`, `"\n\n"`.
  2. `max_wlen = 0` (`NO_MAXWLEN`): arbitrarily long triggerless runs (`> 12`) allowed — covers long Finnish compound words, no-space prose, 20+ char runs without a trigger letter, and non-prose/symbolic streams.
  3. **`E1`-Agnostic:** zero assumptions on `E1[25:29)` / `E1[33:37)` matching `W1` trigger counts.
- **Falsifier:** Any `SAT` (`status=1`) rule is printed immediately and independently audited.

## Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS, incl. Dual `strict=0 / zfree=1`)
1. `CALIB1 ZFREE_DUAL` (planted `0,0` consecutive triggers + `16`-char triggerless run + `E1` trigger mismatch): strict `solve_tog_m` = **`0`**, `solve_tog_m_zfree` = **`1`** (PASS)
2. `CALIB2 ZFREE_TOG2` ($M=2$ `{s=28, s=41}`, `MONGEAN_0`, `0,0` + `16`-char run): `status=1` (PASS)
3. `CALIB3 ZFREE_P5_SP` (Period-5 `NOITA` Trigger Shuffle, `s=28`, `0,0` + `16`-char run): `status=1` (PASS)
4. `CALIB4 ZFREE_K29_NONROT` (Finnish `K=29` using letters `27, 28`, Deck-Reversal `AGL_82_56`, `PRE-STEP`, `0,0` + `16`-char run): `status=1` (PASS)

## Exact Results (`1,232.6s` total, `@cap=1.5M`)

| Slice | Family & Parameter Grid (`ZFREE + NO_MAXWLEN + E1-AGNOSTIC`) | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_NA26_30S_PL` | ALL `30` zr strides `[27..56]` $\times$ `NA26` (Plain) | 780 | 780 | **100.00%** | 0 | **0** | 157.5s |
| `P1_ZFREE_NA26_30S_PRE` | ALL `30` zr strides `[27..56]` $\times$ `NA26` (`PRE-STEP`) | 780 | 780 | **100.00%** | 0 | **0** | 128.3s |
| `P2_ZFREE_B300_4S_PL` | `4` core strides `(27,28,35,41)` $\times$ ALL `B300` (Plain) | 1,200 | 1,198 | 99.83% | 0 | 2 | 262.8s |
| `P2_ZFREE_B300_4S_PRE` | `4` core strides `(27,28,35,41)` $\times$ ALL `B300` (`PRE-STEP`) | 1,200 | 1,197 | 99.75% | 0 | 3 | 155.5s |
| `P3_ZFREE_NONROT64_NA26` | ALL `53` zr `AGL(1,83)` (Deck-Reversal/Doubling) + `11` zr `NA26` $\times$ `NA26` | 1,664 | 1,664 | **100.00%** | 0 | **0** | 114.3s |
| `P4_ZFREE_TOG2..4_NA26` | $M \in \{2,3,4\}$ Trigger-Toggled (Letter-Stride + `{B, B^-1}/{B, R^41 B}`) $\times$ `NA26` | 988 | 988 | **100.00%** | 0 | **0** | 62.1s |
| `P5_ZFREE_P5_EVERY5_NA26` | Period-5 (`NOITA/MAGIC/01234/041`) & Every-5th-Position $\times$ `NA26` $\times$ `4s` | 1,456 | 1,451 | 99.66% | 0 | 5 | 132.2s |
| `P6A_ZFREE_NOSPACE_K26` | No-Space `K=26` (`15` zr strides `[26..40]`, single-letter trigger!) $\times$ `NA26` | 390 | 390 | **100.00%** | 0 | **0** | 34.5s |
| `P6B_ZFREE_FINNISH_K29` | Finnish `K=29` (`15` zr strides `[29..43]`, `ord=[1..28]`) $\times$ `NA26` | 390 | 379 | 97.18% | 0 | 11 | 41.4s |
| `P6C_ZFREE_ALNUM_K37` | Alphanumeric `K=37` (`10` zr strides `[37..46]`, `ord=[1..36]`) $\times$ `NA26` | 260 | 125 | 48.08% | 0 | 135 | 38.9s |
| **Grand Total** | **All 10 Zero-Prose-Assumption Slices (`8,448/8,458 = 99.88%` on `K=26..27`!)** | **9,108** | **8,952** | **98.2872%** | **0** | **156** | **1,232.6s** |

## Scope & Revisit Condition
- **Excluded (model-conditional, ZERO prose/word-length/no-adj/`E1` assumptions):** `8,952 / 9,108 (98.29%)` exact `NO`, `0` `SAT`, including `100.00%` (`0` CAP) on `NA26` ALL `30` zr strides (Plain & `PRE-STEP`), `NONROT64 x NA26`, `M=2..4` Trigger-Toggled `NA26`, and No-Space `K=26` `NA26`.
- **UNKNOWN (not excluded):** `156` rules that reached `cap=1.5M` (`135` in `K=37`, `11` in `K=29`, `5` in `P5`, `5` in `B300`).
- **Revisit:** Reopen the `156` CAPs at higher cap (`10M+`), extend `ZFREE` to `B300` for `TOG/P5/K26/K29`, or test non-catalog arbitrary $B \in S_{83}$ / non-right-action mechanisms.
