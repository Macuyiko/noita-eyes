# N1582 — Complete Uncoupled `(s0, s1)` `3-Class` Closure Across All 5 Non-Standard Modes: `PRE-STEP`, `Space-at-End`, `ASCII-32`, `Unbounded max_wlen=0`, & `OMIT_PREV_PLAINTEXT` (`31,472/31,472 = 100.0000%` NO, `0` CAP)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, bracketed `d=0,3,8`, `no_adj=True`, `cap=400k`. Extends `N1577`/`N1580`'s uncoupled `(s0, s1)` closure to all 5 major alternative step-order / encoding / word-length regimes:
  1. `UNCOUP_PRE_V5_T8`: `3-Class PRE-STEP` (`VOWELS_5` x `TOP8 B` x all `992` `(s0, s1) in [26..57]^2`, `s0 != s1`: `7,936` rules).
  2. `UNCOUP_SP26_V5_T8`: `3-Class Space-at-End` (`j_sp=26`, `a..z=[0..25]` x `TOP8 B` x `992` pairs: `7,936` rules).
  3. `UNCOUP_ASC32_V5_T8`: `3-Class ASCII-32` (`SP={0}`, `A..Z=[33..58]`, `V5={33,37,41,47,53}` x `TOP8 B` x `992` pairs: `7,936` rules).
  4. `UNCOUP_UNB0_V5_T4`: `3-Class Unbounded max_wlen=0` (`VOWELS_5` x `TOP4 B` x `992` pairs: `3,968` rules).
  5. `UNCOUP_OMITPT_VF_T4` & `UNCOUP_OMITPT_ALPH_T4`: `3-Class OMIT_PREV_PLAINTEXT` (shift-down `-1`) on `VOWELS_FIRST` & `ALPH_HALVES` x `TOP4 B` x all `22 x 21 = 462` uncoupled OMIT pairs (`3,696` rules).
- **Calibrations (`3/3` PASS on genuinely uncoupled pairs):**
  - `[CALIB1 PRE 3C (31,47) FO  ]`: `status=1`
  - `[CALIB2 SP26 3C (29,53) M0 ]`: `status=1`
  - `[CALIB3 OMITPT (11,17) VF  ]`: `status=1`

## Results (`742.6s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `UNCOUP_PRE_V5_T8` | 7,936 | 7,936 | 100.00% | 0 | 0 | 119.2s |
| `UNCOUP_SP26_V5_T8` | 7,936 | 7,936 | 100.00% | 0 | 0 | 161.6s |
| `UNCOUP_ASC32_V5_T8` | 7,936 | 7,936 | 100.00% | 0 | 0 | 175.6s |
| `UNCOUP_UNB0_V5_T4` | 3,968 | 3,968 | 100.00% | 0 | 0 | 71.4s |
| `UNCOUP_OMITPT_VF_T4` | 1,848 | 1,848 | 100.00% | 0 | 0 | 31.0s |
| `UNCOUP_OMITPT_ALPH_T4` | 1,848 | 1,848 | 100.00% | 0 | 0 | 43.6s |
| **TOTAL** | **31,472** | **31,472** | **100.0000%** | **0** | **0** | **742.6s** |

## Takeaways & Scope Boundaries
- Achieves **`100.0000%` exact `NO` (`0` SAT, `0` CAP)** across all `31,472` uncoupled `(s0, s1)` rules in `PRE-STEP`, `Space-at-End`, `ASCII-32`, `Unbounded max_wlen=0`, and `OMIT_PREV_PLAINTEXT`.
- Unbracketed `d=0,3,8`, non-`TOP8`/`TOP4` `B`, non-commuting `(U0, U1)`, and arbitrary unknown partitions remain outside scope.
