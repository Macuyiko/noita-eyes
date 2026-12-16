# N1251 — `shift_t0=1` (`pos 0`-Encrypted) `160M` Timestamp PRNG Sweep & Full 9-Panel Cross-Cluster Bridge Discovery

## Part 1 — `shift_t0 = 1` (`pos 0`-Encrypted) `160M` Timestamp & Small-Int PRNG Sweep
- **Motivation:** Closed the `shift_t0 = 1` loophole of `N1240` and `N1246`, where `pos 0` (the 9 distinct panel headers `{50, 80, 36, 76, 63, 34, 27, 77, 33}`) is encrypted directly by `P_0` (`invP0[pos0] < K`) and advances the deck by `R^s` so `E_1 = P_0 o R^s`.
- **Scope:** `160M` seeds (`0..10M` + Unix `2017-01-01..2021-10-01`) x `5` PRNGs (`PM_FLOOR`, `PM_MOD`, `MSVC`, `MSVC_XOR12`, `GLIBC`) x BOTH backward & C++ STL forward Fisher-Yates x BOTH `(P0, B)` & `(B, P0)` x `82` strides (`524.8B` triples total) for Plain `K <= 37` and `OMIT_PREV K <= 45`.
- **Planted Calibration:** 2020 timestamp `seed=1600000058, s=35` with `pos0 = P0[1..9]` recovered `100%`.
- **Result (`87.0s`):** **`0` hits** across all 20 batches.

## Part 2 — Cross-Cluster Isomorph Discovery Connecting All 9 Panels (`data/corpus.json`)
Exhaustive all-pair scan of `data/corpus.json` (plus base-5 eye-digit forensics confirming uniform/unpreserved digits across all isomorphs) uncovered three statistically significant (`p <= 0.001`) cross-cluster isomorphs absent from `data/relations.json`:
1. **`E3` <-> Cluster 2 (4-way):** `E3[63:91) ~ E4[72:100) ~ W4[75:103) ~ E5[73:101)` (`len=28`, `3` exact repeats / `6` confirmed positions; `0/1000` Monte Carlo p-value). Accounts for `8` of the `26` corpus lag-4 repeats (`E3[64]==E3[68]`, `E3[81]==E3[85]` copied across all 4 panels).
2. **`E3` <-> Cluster 1:** `E3[86:109) ~ W1[55:78)` (`len=23`, `3` exact repeats / `6` confirmed positions including fixed point `17->17`; `0/1000` Monte Carlo p-value), starting immediately after `E3[64:89)` (1-char separation at `E3[89]`).
3. **Cluster 3 (`W2 ~ W3 ~ E3`, 3-way):** `W2[12:35) ~ W3[17:40) ~ E3[18:41)` (`len=23`, confirmed core `W2[18:32) ~ W3[23:37) ~ E3[24:38)` including fixed point `W3[29]==E3[30]==81` and lag-2 repeat `W2[21]==W2[23]`, `W3[26]==W3[28]`, `E3[27]==E3[29]`; `1/1000` pairwise Monte Carlo p-value). Accounts for `3` of the `5` corpus lag-2 repeats.
- **Global Graph Audit:** All `12` confirmed isomorph cores connect all `9` panels into a **single `82/83`-symbol component** with **`0/24` commuting squares** and `2` fixed points (`17`, `81`).
- **Cluster-3 Standalone Screen (`W2/W3/E3`, `43 B x 82 s = 3,526`, Plain `K=27`, calibrated in `4,512` nodes):** Independently rejects `1,281/3,526` (`36%`) rules (`NO=1,281, SAT=2,245, CAP=0`, `49.3s`).
